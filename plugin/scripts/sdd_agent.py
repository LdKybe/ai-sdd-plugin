#!/usr/bin/env python3
"""How an agent talks to the SDD dashboard. Standard library only; works wherever HTTPS gets out.

An agent is made on the dashboard's agents page, and belongs to who made it. Its owner connects it
once, in the project's folder:

    sdd_agent.py login --api <address> --site <dashboard address>          # once per machine: a button on the dashboard
    sdd_agent.py join --api <address> --agent <agent id>                   # each agent the person owns

What `join` keeps is in `.sdd/agents/<agent id>/` of the project's main folder, which git ignores; the
sign-in is kept in the person's own folder (`own_folder`, `logins/`), outside every repository. From then on
a conversation, or `listen`, is that agent: `--as <agent id or name>` in front of a command says which
one, and can be left out while the folder holds one agent only.

    sdd_agent.py --as <id> beat --state working --activity "SDD-12 requirements" \\
        --spec web-calculator --stage design --step "done:requirements" --step "doing:design" --step "todo:tasks"
    sdd_agent.py --as <id> watch --once --every 60   # keeps beating; ends when something has arrived
    sdd_agent.py --as <id> ticket SDD-1          # what is new on the issue since you last read it, and the notes
    sdd_agent.py --as <id> ticket SDD-1 --last 5 | --range 3-8 | --all    # older comments, when they are needed
    sdd_agent.py --as <id> ticket SDD-1 --note "Requirements approved. Next: design."   # for whoever goes on
    sdd_agent.py --as <id> ticket SDD-1 --status resolved --comment "Implemented." [--link owner/name:spec]
    sdd_agent.py --as <id> tickets [SDD]
    sdd_agent.py --as <id> say "Half of the tasks are done."
    sdd_agent.py --as <id> committed --spec web-calculator --subject Q-01 --at <answer.at> --commit <sha>
    sdd_agent.py --as <id> run --kind test -- uv run pytest    # runs it, and sends its time, result, and numbers
    sdd_agent.py --as <id> coverage --target backend --percent 87.5
    sdd_agent.py --as <id> listen     # without a conversation: answer each message, and handle each answer, with `claude -p`
    sdd_agent.py --as <id> listen --until-done    # the same for what waits now, then end
    sdd_agent.py --as <id> listen --codex    # the same with Codex (`codex exec`) instead of Claude Code
    sdd_agent.py setup --api <address> --site <dashboard address> --project SDD    # in the project's folder, once: sign in, keep the folder for the dashboard's button (Windows), then `up`
    sdd_agent.py up --api <address> --site <dashboard address> --project SDD    # `listen` for every agent you own there that runs on your own machine
    sdd_agent.py joined               # exit 0 when this folder holds an agent (with --as: that agent)
    sdd_agent.py who                  # the agents this folder holds: id, name, role, project
    sdd_agent.py logout --api <address>   # end the sign-in on this machine and at the sign-in service

How it signs in: `login` asks the dashboard for a code and shows it with an address; the person, signed
in to the dashboard in any browser, sees the same code there and presses a button; this script then
signs in at the dashboard's user pool, which issues the tokens. (With `--sign-in` and `--client`, for an
older dashboard: the sign-in service's own page, OAuth authorization code with PKCE, on a local port.)
Every agent that person owns then runs on that sign-in, and the dashboard checks the owner on every
call. The sign-in lasts 30 days and is renewed by itself while it is used; `logout` revokes it. This
script keeps the access token until it runs out and sends it with every call; the dashboard's gateway
checks the token. No token is ever printed.

`beat` says "I am alive, and this is what I am doing", and prints what waits for the agent: the
messages written to it (each is returned once; one with `ticket` is a comment on that issue that
names the agent) and the answers nobody has committed yet. `watch` also listens (a WebSocket to the
dashboard's event service): when something arrives it beats at once instead of at the next turn of
--every. Where the WebSocket cannot get out, it goes on with the beats alone; --no-live turns it off.

What to do with an answer: write it into `.sdd/specs/<spec>/qa/<subject>.yaml` as the user's own
words (`answer.selected`, `answer.text`), commit, push, and report with `committed`. The subject
`approval:requirements` is the approval of the requirements (`selected` is `approve`, `revise`, or `prototype`).
The subject `settings` holds the settings of that spec alone, which go into its `spec.json`, or, when
`spec` is empty, settings of the whole project, reported without `--spec` (rules/dashboard.md of the plugin).
The subject `checks`, with an empty `spec`, holds the vocabulary checks of the project: the list is saved to
a file, which the answer names as `file`.
"""

import argparse
import base64
import hashlib
import json
import os
import re
import socket
import ssl
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterator

SCOPE = "sdd/agent"
LOGIN_PORTS = (53682, 53683, 53684)  # where the browser comes back to; the sign-in service knows these
STAGES = ("requirements", "design", "tasks", "implementation", "release", "validation", "reflection")
AGENT: dict[str, Any] = {}  # the agent this run is: its folder and what `join` kept there


def main_checkout() -> Path | None:
    """The project's main folder, also when this folder is one of its git worktrees."""
    import subprocess

    try:
        asked = ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"]
        shared = subprocess.run(asked, capture_output=True, text=True, check=True).stdout.strip()  # noqa: S603
    except (OSError, subprocess.CalledProcessError):
        return None
    return Path(shared).parent if shared else None


def origin() -> str | None:
    """The repository on GitHub this folder is a clone of, as owner/name."""
    import subprocess

    try:
        url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True, check=True).stdout  # noqa: S603, S607
    except (OSError, subprocess.CalledProcessError):
        return None
    found = re.search(r"github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?\s*$", url)
    return f"{found.group(1)}/{found.group(2)}" if found else None


# What this machine keeps in `.sdd`, beside the specs: it never goes into the repository.
LOCAL = "/.gitignore\n/agents/\n/handoff/\n/logins/\n/sdd_agent.py\n/up-*\n"


def home(make: bool = False) -> Path | None:
    """The `.sdd` folder the agents of this project are kept in: this folder's or one above's, else the main checkout's."""
    if named := os.environ.get("SDD_HOME"):
        return Path(named)
    here = Path.cwd()
    main = main_checkout()
    for folder in (here, *here.parents, *([main] if main else [])):
        if (folder / ".sdd" / "agents").is_dir():
            return folder / ".sdd"
    return (main or here) / ".sdd" if make else None


def kept() -> list[dict[str, Any]]:
    """The agents this folder holds."""
    base = home()
    out = []
    for old in sorted(base.glob("agents/*/key.json")) if base else []:  # what earlier versions kept
        try:
            signed_in = json.loads(old.read_text(encoding="utf-8")).get("login")
        except (OSError, ValueError):
            signed_in = False
        if signed_in and not (old.parent / "agent.json").exists():
            old.replace(old.parent / "agent.json")
        else:
            old.unlink(missing_ok=True)  # an agent's key: keys are gone, so `join` connects it again
        (old.parent / "token.json").unlink(missing_ok=True)
    for file in sorted(base.glob("agents/*/agent.json")) if base else []:
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        out.append({name: data.get(name) for name in ("id", "name", "role", "project")} | {"folder": file.parent})
    return out


def choose(named: str | None) -> dict[str, Any] | None:
    """The agent `--as` names (by id or name), or the only one there is."""
    found = kept()
    if named:
        found = [agent for agent in found if named in (agent["id"], agent["name"])]
    return found[0] if len(found) == 1 else None


def me() -> dict[str, Any]:
    if not AGENT:
        names = ", ".join(f"{agent['name']} ({agent['id']})" for agent in kept())
        sys.exit(
            f"Say which agent with --as <id or name>: this folder holds {names}." if names
            else "No agent is connected in this folder. Make one on the dashboard and run `sdd_agent.py join` here."
        )  # fmt: skip
    return AGENT


def secret_file(folder: Path, name: str, text: str) -> None:
    # Written beside the file and moved over it, so that another agent of the same person never reads
    # half a file (and takes the sign-in for gone).
    file, draft = folder / name, folder / f"{name}.{os.getpid()}-{threading.get_ident()}.tmp"
    draft.touch(mode=0o600, exist_ok=True)
    draft.chmod(0o600)
    draft.write_text(text, encoding="utf-8")
    os.replace(draft, file)


def machine() -> str:
    """Where an agent runs, for the dashboard. A WSL has the host name of its Windows: its own name comes behind."""
    return " ".join([socket.gethostname(), *os.environ.get("WSL_DISTRO_NAME", "").split()])


def own_folder() -> Path:
    """What this machine keeps for all projects. `start.ps1` and `start.sh` of the dashboard name the same one."""
    return Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share") / "ai-sdd-dashboard"


def login_file(api: str) -> Path:
    """Where the person's sign-in to one dashboard is kept: in their own folder, outside every repository."""
    base = Path(os.environ.get("SDD_LOGINS") or own_folder() / "logins")
    return base / (hashlib.sha256(api.rstrip("/").encode()).hexdigest()[:16] + ".json")


def oauth(sign_in_url: str, path: str, fields: dict[str, str]) -> dict[str, Any]:
    """One call to the sign-in service's OAuth endpoints. Raises ValueError with the service's reason."""
    request = urllib.request.Request(  # noqa: S310
        sign_in_url.rstrip("/") + path,
        method="POST",
        data=urllib.parse.urlencode(fields).encode(),
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        try:
            reason = json.loads(error.read()).get("error", "")
        except ValueError:
            reason = ""
        raise ValueError(reason or f"HTTP {error.code}") from None
    except urllib.error.URLError as error:
        raise ConnectionError(str(error.reason)) from None  # not reached: says nothing about the sign-in


def cognito(region: str, action: str, fields: dict[str, Any]) -> dict[str, Any]:
    """One call to the user pool's public API (no AWS credentials). ValueError carries the pool's reason."""
    request = urllib.request.Request(  # noqa: S310
        f"https://cognito-idp.{region}.amazonaws.com/",
        method="POST",
        data=json.dumps(fields).encode(),
        headers={
            "content-type": "application/x-amz-json-1.1",
            "x-amz-target": f"AWSCognitoIdentityProviderService.{action}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        try:
            reason = str(json.loads(error.read()).get("__type", "")).split("#")[-1]
        except ValueError:
            reason = ""
        raise ValueError(reason or f"HTTP {error.code}") from None
    except urllib.error.URLError as error:
        raise ConnectionError(str(error.reason)) from None


def issued(result: dict[str, Any]) -> dict[str, Any]:
    """The pool's answer in the names the kept sign-in uses."""
    got = result.get("AuthenticationResult") or {}
    if not got.get("AccessToken"):
        raise ValueError("no token came back")
    return {"access_token": got["AccessToken"], "expires_in": got.get("ExpiresIn", 3600), "refresh_token": got.get("RefreshToken")}


def ask(api: str, path: str, body: dict[str, Any], usage_key: str = "") -> dict[str, Any]:
    """A call to the dashboard that needs no token: a machine that is not connected yet has none.

    `usage_key` is the API key the dashboard's gateway meters these calls by. It is no credential.
    """
    headers = {"content-type": "application/json"} | ({"x-api-key": usage_key} if usage_key else {})
    request = urllib.request.Request(api + path, method="POST", data=json.dumps(body).encode(), headers=headers)  # noqa: S310
    try:
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as error:
        raise ValueError(f"HTTP {error.code}") from None
    except urllib.error.URLError as error:
        raise ConnectionError(str(error.reason)) from None


def connect(args: argparse.Namespace) -> None:
    """Connect this machine to the person's sign-in: they press a button on the dashboard, in any browser.

    The machine gets a secret, which it keeps to itself, and a short code, which it shows. The person
    opens the dashboard's page, sees the same code there, and presses the button. The machine then signs
    in at the user pool with the secret as its answer. No password is typed here, and nothing has to come
    back to this machine from the browser, so the browser may be on another machine.
    """
    import platform
    import webbrowser

    api, site = args.api.rstrip("/"), args.site.rstrip("/")
    try:
        started = ask(api, "/connect", {"machine": platform.node()}, args.usage_key)
    except ValueError as error:
        why = {
            "HTTP 403": "The dashboard wants the usage key: copy the command from the dashboard again, and run the `login` it gives.",
            "HTTP 429": "Too many connections were asked for; the dashboard's limit for them is reached. Try again later.",
        }.get(str(error), "It may be older than this plugin.")
        sys.exit(f"The dashboard did not start the connection ({error}). {why}")
    except ConnectionError as error:
        sys.exit(f"The dashboard could not be reached ({error}).")
    code, secret = started["user_code"], started["device_code"]
    address = f"{site}/connect?code={urllib.parse.quote(code)}"
    opened = False if args.no_browser else webbrowser.open(address)
    # The address is printed even when a browser opened: that browser may not be one the person sees, and an
    # agent that runs this has to pass the address on, because the person does not see a command's output.
    print(f"""Open the address in a browser where you are signed in to the dashboard (any machine), check that the page shows the same code, and press the button to connect. The code lasts {started.get("expires_in", 600) // 60} minutes.{" (A browser was opened on this machine.)" if opened else ""}

{address}

Code: {code}

If you are an agent: the user does not see this output. Before you wait, write a reply whose text contains the address above in full, on a line of its own and outside a code block, so that it can be clicked, and the code. Never write only "the address shown". Repeat both in every later reply until this command ends.""")
    sys.stdout.flush()
    until, username = time.time() + min(args.wait, started.get("expires_in", 600)), ""
    while time.time() < until:
        time.sleep(started.get("interval", 3))
        try:
            state = ask(api, "/connect/poll", {"device_code": secret}, args.usage_key)
        except (ValueError, ConnectionError):
            continue
        if state.get("status") == "approved":
            username = state.get("username", "")
            break
        if state.get("status") != "pending":
            sys.exit("The connection was refused on the dashboard, or its time ran out. Run `login` again.")
    if not username:
        sys.exit("Nobody pressed the button in time. Run `login` again.")
    region, client = started["region"], started["client"]
    try:
        asked = cognito(region, "InitiateAuth", {"AuthFlow": "CUSTOM_AUTH", "ClientId": client, "AuthParameters": {"USERNAME": username}})
        got = issued(cognito(region, "RespondToAuthChallenge", {
            "ClientId": client, "ChallengeName": "CUSTOM_CHALLENGE", "Session": asked.get("Session", ""),
            "ChallengeResponses": {"USERNAME": username, "ANSWER": secret},
        }))  # fmt: skip
    except (ValueError, ConnectionError) as error:
        sys.exit(f"The sign-in service did not accept the connection ({error}). Run `login` again.")
    keep_login(api, {"api": api, "client": client, "region": region}, got)
    print("Connected: this machine is signed in. `join --api <address> --agent <agent id>` connects each agent you own.")


def keep_login(api: str, data: dict[str, Any], got: dict[str, Any]) -> dict[str, Any]:
    data = data | {"access_token": got["access_token"], "expires_at": time.time() + int(got.get("expires_in", 3600))}
    if got.get("refresh_token"):
        data["refresh_token"] = got["refresh_token"]
    file = login_file(api)
    file.parent.mkdir(parents=True, exist_ok=True)
    secret_file(file.parent, file.name, json.dumps(data))
    return data


def login(args: argparse.Namespace) -> None:
    """Sign the person in, in their browser, and keep the sign-in on this machine.

    OAuth authorization code with PKCE: the browser goes to the sign-in service's page, and comes back to
    a port of this machine with a code, which is exchanged for tokens. Nothing secret is printed.
    """
    import http.server
    import secrets
    import webbrowser

    api = args.api.rstrip("/")
    had = logged_in(api)
    if had and not args.again:
        try:  # signed in already: once per machine is enough, whichever agent or folder asks
            renew(api, had)
            return None if getattr(args, "quiet", False) else print("Already signed in on this machine. `join --api <address> --agent <agent id>` connects each agent you own.")
        except ConnectionError as error:
            sys.exit(f"The sign-in service could not be reached ({error}). The sign-in on this machine is kept; try again.")
        except ValueError:
            pass  # it has ended: sign in anew
    if args.site:
        return connect(args)
    if not (args.sign_in and args.client):
        sys.exit("Give --site <the dashboard's address>, as the agent's card on the dashboard shows it.")
    service, client = args.sign_in.rstrip("/"), args.client
    verifier, state = secrets.token_urlsafe(64), secrets.token_urlsafe(24)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    came: dict[str, str] = {}

    class Back(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            url = urllib.parse.urlsplit(self.path)
            if url.path != "/callback":
                self.send_error(404)
                return
            came.update({name: values[0] for name, values in urllib.parse.parse_qs(url.query).items()})
            done = came.get("state") == state and "code" in came
            text = "Signed in. You can close this tab." if done else "The sign-in did not complete. Close this tab and try again."
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"<!doctype html><title>SDD</title><p>{text}</p>".encode())

        def log_message(self, *shown: Any) -> None:
            return

    server = None
    for port in LOGIN_PORTS:
        try:
            server = http.server.HTTPServer(("127.0.0.1", port), Back)
            break
        except OSError:
            continue
    if not server:
        sys.exit(f"None of the ports {', '.join(map(str, LOGIN_PORTS))} is free on this machine. Close what uses one and try again.")
    back = f"http://localhost:{server.server_port}/callback"
    asked = {
        "response_type": "code", "client_id": client, "redirect_uri": back, "scope": f"openid email {SCOPE}",
        "state": state, "code_challenge": challenge, "code_challenge_method": "S256",
    }  # fmt: skip
    address = f"{service}/oauth2/authorize?{urllib.parse.urlencode(asked)}"
    opened = False if args.no_browser else webbrowser.open(address)
    print("Sign in to the dashboard in the browser that opened." if opened else "Open this address in a browser on this machine and sign in:")
    if not opened:
        print(address)
    sys.stdout.flush()
    server.timeout, until = 1, time.time() + args.wait
    while not came and time.time() < until:
        server.handle_request()
    server.server_close()
    if not came:
        sys.exit("Nobody signed in in time. Run `login` again.")
    if came.get("state") != state or "code" not in came:
        sys.exit(f"The sign-in did not complete ({came.get('error_description') or came.get('error') or 'no code came back'}).")
    try:
        got = oauth(service, "/oauth2/token", {
            "grant_type": "authorization_code", "client_id": client, "code": came["code"],
            "redirect_uri": back, "code_verifier": verifier,
        })  # fmt: skip
    except (ValueError, ConnectionError) as error:
        sys.exit(f"The sign-in service refused the code ({error}).")
    keep_login(api, {"api": api, "sign_in": service, "client": client}, got)
    print("Signed in on this machine. `join --api <address> --agent <agent id>` connects each agent you own.")


def logged_in(api: str) -> dict[str, Any] | None:
    try:
        return json.loads(login_file(api).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def renew(api: str, had: dict[str, Any]) -> dict[str, Any]:
    """New tokens on the kept sign-in. ValueError: the sign-in has ended. ConnectionError: not reached."""
    if had.get("region"):  # connected from the dashboard: the user pool's own API renews it
        got = issued(cognito(had["region"], "InitiateAuth", {
            "AuthFlow": "REFRESH_TOKEN_AUTH", "ClientId": had["client"],
            "AuthParameters": {"REFRESH_TOKEN": had.get("refresh_token", "")},
        }))  # fmt: skip
        return keep_login(api, had, got | {"refresh_token": got.get("refresh_token") or had.get("refresh_token")})
    got = oauth(had["sign_in"], "/oauth2/token", {
        "grant_type": "refresh_token", "client_id": had["client"], "refresh_token": had.get("refresh_token", ""),
    })  # fmt: skip
    return keep_login(api, had, got)


def user_token(api: str, fresh: bool = False) -> str:
    """The signed-in person's access token: the kept one while it lasts, else renewed with the refresh token."""
    again = "Connect this machine again: run `sdd_agent.py login` with the values the agent's card on the dashboard gives."
    had = logged_in(api)
    if not had:
        sys.exit("Nobody is signed in to this dashboard on this machine. " + again)
    if not fresh and had.get("expires_at", 0) - time.time() > 120:
        return had["access_token"]
    try:
        return renew(api, had)["access_token"]
    except ConnectionError as error:
        sys.exit(f"The sign-in service could not be reached ({error}). The sign-in on this machine is kept; try again.")
    except ValueError as error:
        sys.exit(f"The sign-in on this machine has ended ({error}). " + again)


def logout(args: argparse.Namespace) -> None:
    """End the sign-in: revoke it at the sign-in service, and remove it from this machine."""
    api = args.api.rstrip("/")
    had = logged_in(api)
    if not had:
        return print("Nobody is signed in to this dashboard on this machine.")
    revoked = True
    try:
        if had.get("region"):
            cognito(had["region"], "RevokeToken", {"Token": had.get("refresh_token", ""), "ClientId": had["client"]})
        else:
            oauth(had["sign_in"], "/oauth2/revoke", {"token": had.get("refresh_token", ""), "client_id": had["client"]})
    except (ValueError, ConnectionError):
        revoked = False
    login_file(api).unlink(missing_ok=True)
    print("Signed out." if revoked else "Removed from this machine. The sign-in service could not be reached to revoke it.")


def token(fresh: bool = False, api: str = "") -> str:
    """The access token of the person the agent runs on, or, with `api`, of the person signed in to that dashboard."""
    api = api or json.loads((me()["folder"] / "agent.json").read_text(encoding="utf-8"))["api"]
    if not logged_in(api) and urllib.parse.urlsplit(api).hostname in ("localhost", "127.0.0.1"):
        return "local"  # a dashboard run on this machine: nothing checks a token there
    return user_token(api, fresh)


def call(method: str, path: str, body: dict[str, Any] | None = None, api: str = "", named: str = "") -> Any:
    """Call the dashboard as this agent, or, with `api`, as the signed-in person (for the agent `named`, if one)."""
    agent = {"api": api, "id": named} if api else json.loads((me()["folder"] / "agent.json").read_text(encoding="utf-8"))
    for attempt in (1, 2):
        request = urllib.request.Request(  # noqa: S310
            agent["api"].rstrip("/") + path,
            method=method,
            data=json.dumps(body).encode() if body is not None else None,
            headers={
                "authorization": f"Bearer {token(attempt == 2, api)}",
                "content-type": "application/json",
                "x-sdd-agent": agent["id"],  # which of the person's agents this is
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
                return json.loads(response.read() or b"null")
        except urllib.error.HTTPError as error:
            text = error.read().decode(errors="replace")[:300]
            if error.code == 401 and attempt == 1:
                continue  # the kept token may have run out early: renew it, once
            if error.code == 401:
                sys.exit("The dashboard refused the sign-in on this machine. Run `sdd_agent.py login` again.")
            if error.code == 403 and "not yours" in text:
                sys.exit("The dashboard does not know this agent as yours. It was deleted, or someone else added it.")
            sys.exit(f"{method} {path}: HTTP {error.code} {text}")
        except urllib.error.URLError as error:
            sys.exit(f"{method} {path}: {error.reason}")
    return None


def kept_in(talk: str) -> Path:
    """The folder of one conversation of the agent. The one it has without a name is the agent's own folder."""
    folder = me()["folder"] / "talks" / re.sub(r"[^A-Za-z0-9._-]", "_", talk) if talk else me()["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def saved(talk: str | None = None) -> dict[str, Any]:
    try:
        return json.loads((kept_in(os.environ.get("SDD_TALK", "") if talk is None else talk) / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


PICTURE = re.compile(r"\]\(image:([0-9a-f]{24}\.(?:png|jpg|gif|webp))\)")


def with_pictures(text: str, ref: str | None) -> str:
    """The text of an issue's comment, with its pictures fetched into the agent's folder and named by their paths there."""

    def fetched(found: re.Match[str]) -> str:
        name = found[1]
        file = me()["folder"].resolve() / "images" / name
        if not file.exists():
            try:
                url = call("GET", f"/agent/tickets/{ref}/images/{name}")["url"]
                with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 - no token goes there: the address is signed
                    data = response.read()
            except (OSError, SystemExit) as error:  # the words come only once: they go on without the picture
                return f"](image:{name}) (the picture could not be fetched: {error})"
            file.parent.mkdir(exist_ok=True)
            part = file.with_name(f"{name}.{os.getpid()}-{threading.get_ident()}")  # whole, or not there
            part.write_bytes(data)
            part.replace(file)
        return f"](<{file.as_posix()}>)"

    return PICTURE.sub(fetched, text) if ref else text


# A picture in Markdown; and code, which is found first so that what stands in it is left alone.
SHOWN = re.compile(r"(?P<code>^[ \t]*(?P<fence>```+|~~~+).*?(?:^[ \t]*(?P=fence)|\Z)|(?P<tick>`+)(?!`).+?(?<!`)(?P=tick)(?!`))|!\[(?P<alt>[^\]\n]*)\]\((?:<(?P<inside>[^>\n]+)>|(?P<bare>[^)\n]+))\)", re.DOTALL | re.MULTILINE)
PICTURE_BYTES = 5_000_000  # what the dashboard takes


def picture_type(data: bytes) -> str | None:
    """What the file is by its first bytes, whatever its name says: so nothing but a picture is ever sent."""
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    starts = {b"\x89PNG\r\n\x1a\n": "image/png", b"\xff\xd8\xff": "image/jpeg", b"GIF87a": "image/gif", b"GIF89a": "image/gif"}
    return next((kind for start, kind in starts.items() if data.startswith(start)), None)


def send_picture(path: str, ref: str) -> str:
    """Send a picture for a comment on the issue. Returns the name the comment calls it by."""
    if path.lower().startswith("file:"):
        path = urllib.request.url2pathname(urllib.parse.urlsplit(path).path)
    file = Path(path).expanduser()
    if not file.is_file():
        file = Path(urllib.parse.unquote(path)).expanduser()
    if file.stat().st_size > PICTURE_BYTES:
        raise ValueError("it is larger than 5 MB")
    data = file.read_bytes()
    kind = picture_type(data)
    if not kind:
        raise ValueError("it is not a PNG, JPEG, GIF, or WebP file")
    place = call("POST", f"/agent/tickets/{ref}/images", {"type": kind, "size": len(data)})
    request = urllib.request.Request(place["url"], method="PUT", data=data, headers={"content-type": kind})  # noqa: S310 - no token goes there: the address is signed
    with urllib.request.urlopen(request, timeout=60):  # noqa: S310
        return place["name"]


def send_pictures(text: str, ref: str) -> str:
    """The text as it is posted on the issue: the pictures it names by a path on this machine are sent first."""
    sent: dict[str, str] = {}

    def shown(found: re.Match[str]) -> str:
        path = (found["inside"] or found["bare"] or "").strip()
        if found["code"] or re.match(r"(?:https?|data|image):", path, re.IGNORECASE):
            return found[0]
        if path not in sent:
            try:
                sent[path] = f"(image:{send_picture(path, ref)})"
            except (OSError, ValueError, SystemExit) as error:  # the words are posted all the same
                why = error.strerror if isinstance(error, OSError) and error.strerror else error
                name = path.replace("\\", "/").rsplit("/", 1)[-1]
                return f"{found['alt']} (the picture `{name}` could not be sent: {why})"
        return f"![{found['alt']}]{sent[path]}"

    return SHOWN.sub(shown, text)


def may_read(folder: Path) -> str:
    """The permission rule for reading in one folder, which can be outside the one the session works in."""
    where = folder.resolve().as_posix()
    if where[1:2] == ":":  # C:/… is /c/… in a rule
        where = f"/{where[0].lower()}{where[2:]}"
    return f"Read(/{where}/**)"


def may_call(client: str, *commands: str) -> list[str]:
    """The permission rules for commands of this script. A rule for Bash does not count for the PowerShell tool,
    which is the first choice of Claude Code on Windows."""
    return [f"{tool}({client} {command} *)" for tool in ("Bash", "PowerShell") for command in commands]


def beat(args: argparse.Namespace) -> dict[str, Any]:
    """Send what the agent is doing. Options left out keep the value of the last beat.

    In a conversation that `listen` started for one spec, it is what that conversation is doing (`SDD_TALK`)."""
    talk = getattr(args, "talk", None)
    talk = os.environ.get("SDD_TALK", "") if talk is None else talk
    mine = {
        name: value
        for name in ("repo", "spec", "location", "state", "activity", "stage", "interval")
        if (value := getattr(args, name, None)) is not None
    }
    if getattr(args, "step", None) is not None:
        mine["steps"] = [{"state": s.split(":", 1)[0], "text": s.split(":", 1)[1]} for s in args.step]
    before = saved(talk)
    if mine.get("spec", before.get("spec")) != before.get("spec"):
        before.pop("stage", None)  # another spec: its stage is not known yet
    now = before | mine
    now.setdefault("location", machine())
    if "repo" not in now and (repo := origin()):
        now["repo"] = repo
    result = call("POST", "/agent/heartbeat", now | ({"talk": talk} if talk else {}))
    early = me()["folder"] / "early.json"  # what waited when the agent was joined: a message comes only once
    if early.exists():
        result["messages"] = json.loads(early.read_text(encoding="utf-8")) + result["messages"]
        early.unlink()
    for message in result["messages"]:
        message["text"] = with_pictures(message["text"], message.get("ticket"))
    (kept_in(talk) / "state.json").write_text(json.dumps(now, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


class Line:
    """A WebSocket to the dashboard's Events API, on the agent's own channel. Standard library only.

    What arrives carries no content. It only says "something waits for you": the caller beats.
    """

    def __init__(self, live: dict[str, str]) -> None:
        auth = {"host": live["http"], "Authorization": token()}
        header = base64.urlsafe_b64encode(json.dumps(auth).encode()).decode().rstrip("=")
        self.sock = self._connect(live["realtime"])
        self.buffer = b""
        self.frame = b""  # what was read of the frame in hand, put back if the wait ends in its middle
        nonce = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall(
            (
                f"GET /event/realtime HTTP/1.1\r\nHost: {live['realtime']}\r\nUpgrade: websocket\r\n"
                f"Connection: Upgrade\r\nSec-WebSocket-Key: {nonce}\r\nSec-WebSocket-Version: 13\r\n"
                f"Sec-WebSocket-Protocol: aws-appsync-event-ws, header-{header}\r\n\r\n"
            ).encode()
        )
        status = self._head()
        if " 101 " not in status:
            raise OSError(f"the Events API refused the WebSocket: {status.strip()}")
        self.send({"type": "connection_init"})
        self.quiet = self._expect("connection_ack").get("connectionTimeoutMs", 300_000) / 1000
        self.send({"type": "subscribe", "id": os.urandom(8).hex(), "channel": live["channel"], "authorization": auth})
        self._expect("subscribe_success")
        self.heard = time.monotonic()

    @staticmethod
    def _connect(host: str) -> ssl.SSLSocket:
        """Straight out, or through the proxy of HTTPS_PROXY (CONNECT) where there is one."""
        proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
        if proxy and not urllib.request.proxy_bypass(host):
            via = urllib.parse.urlsplit(proxy if "://" in proxy else "http://" + proxy)
            raw = socket.create_connection((via.hostname, via.port or 8080), timeout=30)
            raw.sendall(f"CONNECT {host}:443 HTTP/1.1\r\nHost: {host}:443\r\n\r\n".encode())
            answer = b""
            while b"\r\n\r\n" not in answer:
                more = raw.recv(4096)
                if not more:
                    raise OSError("the proxy closed the connection")
                answer += more
            if b" 200 " not in answer.split(b"\r\n", 1)[0]:
                raise OSError(f"the proxy refused {host}: {answer.split(b'\r\n', 1)[0].decode(errors='replace')}")
        else:
            raw = socket.create_connection((host, 443), timeout=30)
        return ssl.create_default_context().wrap_socket(raw, server_hostname=host)

    def _take(self, size: int) -> bytes:
        while len(self.buffer) < size:
            more = self.sock.recv(65536)
            if not more:
                raise OSError("the Events API closed the connection")
            self.buffer += more
        taken, self.buffer = self.buffer[:size], self.buffer[size:]
        self.frame += taken
        return taken

    def _head(self) -> str:
        while b"\r\n\r\n" not in self.buffer:
            more = self.sock.recv(65536)
            if not more:
                raise OSError("the Events API closed the connection")
            self.buffer += more
        head, self.buffer = self.buffer.split(b"\r\n\r\n", 1)
        return head.decode(errors="replace").split("\r\n", 1)[0] + " "

    def _frame(self, opcode: int, payload: bytes) -> None:
        mask = os.urandom(4)
        size = len(payload)
        head = bytes([0x80 | opcode]) + (
            bytes([0x80 | size]) if size < 126 else bytes([0x80 | 126]) + struct.pack(">H", size) if size < 65536
            else bytes([0x80 | 127]) + struct.pack(">Q", size)
        )
        self.sock.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def send(self, message: dict[str, Any]) -> None:
        self._frame(0x1, json.dumps(message).encode())

    def receive(self) -> dict[str, Any]:
        """The next message. Raises TimeoutError when the socket's timeout passes with nothing to read."""
        text = b""
        while True:
            self.frame = b""
            try:
                first, second = self._take(2)
                size = second & 0x7F
                if size == 126:
                    (size,) = struct.unpack(">H", self._take(2))
                elif size == 127:
                    (size,) = struct.unpack(">Q", self._take(8))
                payload = self._take(size)
            except TimeoutError:
                self.buffer = self.frame + self.buffer
                raise
            opcode = first & 0x0F
            if opcode == 0x8:
                raise OSError("the Events API closed the connection")
            if opcode == 0x9:
                self._frame(0xA, payload)
            elif opcode in (0x0, 0x1):
                text += payload
                if first & 0x80:
                    return json.loads(text)

    def _expect(self, kind: str) -> dict[str, Any]:
        while True:
            message = self.receive()
            if message.get("type") == kind:
                return message
            if "error" in str(message.get("type")):
                raise OSError(f"the Events API answered {json.dumps(message)[:300]}")

    def wait(self, until: float) -> bool:
        """True as soon as something waits for the agent, False when `until` (time.monotonic) comes."""
        while (left := until - time.monotonic()) > 0:
            if not self.buffer:
                self.sock.settimeout(left)
            try:
                message = self.receive()
            except TimeoutError:
                break
            self.heard = time.monotonic()
            if message.get("type") == "data":
                return True
        if time.monotonic() - self.heard > self.quiet:
            raise OSError("the Events API has gone quiet")
        return False

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


def watch(args: argparse.Namespace, talks: "Talks | None" = None) -> None:
    """Beat and listen. What arrives is printed, or handed to the agent's conversations when there are."""
    args.interval = args.every
    line: Line | None = None
    told = False
    try:
        while True:
            result = talks.look() if talks else beat(args)
            for kind in () if talks else ("messages", "answers"):
                for item in result[kind]:
                    print(json.dumps({"kind": kind[:-1], **item}, ensure_ascii=False), flush=True)
            if args.once and (result["messages"] or result["answers"]):
                return
            until = time.monotonic() + args.every
            try:
                if line is None and result.get("live") and not args.no_live:
                    line = Line(result["live"])
                    if not talks:
                        print(json.dumps({"kind": "live", "listening": True}), file=sys.stderr, flush=True)
                if line is not None and line.wait(until):
                    continue
            except (OSError, ValueError, KeyError) as error:
                if line is not None:
                    line.close()
                    line = None
                if not told:
                    print(f"Not listening ({error}); going on with a beat every {args.every} s.", file=sys.stderr)
                    told = True
            time.sleep(max(0.0, until - time.monotonic()))
    except KeyboardInterrupt:
        if talks:
            talks.stop()
        args.state, args.activity = "stopped", ""
        beat(args)


TO_SHOW = "To show a picture in it, write `![<what it shows>](<absolute path of the file>)`: PNG, JPEG, GIF, or WebP, up to 5 MB."
CALLED = """You are the agent "{name}" (role: {role}) of project {project} on the SDD dashboard.

Rules:
- You talk with people and with the other agents only through the comments of the dashboard's issues. The last text you print is posted as it is, as your comment on {where}. Write it in the language of the comment you answer. {pictures}
- To hand work to another role, look first, each time, for an agent that has it: `{client} agents --role <spec-manager|designer|implementer|validator|reflector>` lists the running ones of your owner. To ask one, write @<its name> in that text: the comment calls it, and you do not start a session or a subagent for that role. When none is listed, start the role as `rules/sessions.md` says. Ask an agent of somebody else only when a person named it in a comment.
- When you need a person's answer or approval, or another agent's result, say what you wait for and end. You are called again, in this same session, when the comment arrives. So never run `watch` or `listen`: what called you is listening.
- This session goes on from call to call, so what was said before is with you. {alone}{fresh}Read older comments only when you need them (`{client} ticket {where} --last <n>`, `--range <i>-<j>`, `--all`).
- At a point where the work could be picked up by another session, keep a short note on the issue: `{client} ticket {where} --note "<where it stands, what was decided, what comes next>"`. It replaces the note before; keep it under 20 lines.
- Run each of these commands on its own and begin it exactly as written here (no `&`, `cd`, or variable in front, the path quoted as here), with texts in single quotes: in another form it needs a permission that nobody can give here.
- A comment that needs no answer ("thanks", "understood") gets none: print only `-` and nothing is posted.
- Where to work is in `rules/workspace.md`.

--- {what} by {by} on {where} ---
{text}"""
ANSWERED = """The user answered on the dashboard. The answers, one on each line, in the user's own words:

{answers}

Handle all of them as `rules/dashboard.md` says of `answers`: write them into the repository, commit, push, and report each with `{client} committed`. Then go on with the work that waited for them. One that is in the repository already is only reported."""
ALONE = "It is for the spec of {where} alone; you work on other specs in sessions of their own, maybe at this moment. "


def client_of(agent: dict[str, Any]) -> str:
    """The command a session runs this script with, as this agent."""
    import shlex

    python = "python" if os.name == "nt" else "python3"
    script = (agent["folder"].parent.parent / "sdd_agent.py").resolve().as_posix()
    return f"{python} {shlex.quote(script)} --as {agent['id']}"


def answer_line(answer: dict[str, Any], folder: Path) -> str:
    """An answer as the session reads it. The vocabulary checks are a long list that must arrive unchanged:
    it is saved beside the agent's own files, and the line names the file (rules/dashboard.md of the plugin)."""
    said = {name: answer.get(name) for name in ("spec", "subject", "selected", "text", "by", "at")}
    if answer["subject"] == "checks" and not answer["spec"]:
        file = folder / "checks.json"
        file.write_text(answer.get("text") or "[]", encoding="utf-8")
        said = said | {"text": "", "file": file.as_posix()}
    return json.dumps(said, ensure_ascii=False)


def arrived(result: dict[str, Any]) -> list[dict[str, Any]]:
    """What a beat brought for the agent's own session: the messages, and the answers it has not been given.

    An answer comes with every beat until it is committed, and to every agent of the repository. The spec
    manager takes it; the orchestrator only when no running spec manager gets it; the other roles never.
    One without a spec is about the project's settings: the dashboard gives it to one agent alone, which takes it.
    The answers of one spec that arrive together are one piece of work.
    """
    agent = me()
    if not result["answers"] or agent["role"] in ("designer", "implementer", "validator", "reflector"):
        return result["messages"]
    given = agent["folder"] / "answers.json"  # on disk: `--until-done` is a new process each time
    try:
        before = json.loads(given.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        before = []
    new = [a for a in result["answers"] if [a["spec"], a["subject"], a["at"]] not in before]
    if new and agent["role"] != "spec-manager":
        managers = call("GET", "/agent/agents?role=spec-manager")["agents"]
        new = [a for a in new if not a["spec"] or not any(m.get("spec") in (None, "", a["spec"]) for m in managers)]
    if new:
        before += [[a["spec"], a["subject"], a["at"]] for a in new]
        given.write_text(json.dumps(before[-200:]), encoding="utf-8")
    together: dict[str, list[dict[str, Any]]] = {}
    for a in new:
        together.setdefault(a["spec"], []).append(a)
    return result["messages"] + [
        {
            "what": "answer",
            "spec": of[0]["spec"],
            "ticket": of[0].get("ticket"),
            "by": of[0].get("by"),
            "text": ANSWERED.format(
                answers="\n".join(answer_line(a, agent["folder"]) for a in of),
                client=client_of(agent),
            ),
        }
        for of in together.values()
    ]


def talk_of(message: dict[str, Any]) -> str:
    """Which of the agent's conversations a message belongs to. The orchestrator has one for the whole project. The
    others have one for each spec, named after its issue, so that it is the same one before the spec exists."""
    if me()["role"] == "orchestrator":
        return ""
    return message.get("talk") or message.get("ticket") or message.get("spec") or "general"


class Talks:
    """The conversations of an agent that listens. Each answers one message after the other; they run side by side."""

    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.until = time.monotonic() + args.timeout if args.until_done else None  # when a container has to be done
        self.queues: dict[str, list[dict[str, Any]]] = {}  # of the conversations that work now
        self.running: dict[str, Any] = {}  # their Claude Code or Codex
        self.changed = threading.Condition(threading.RLock())
        self.beating = threading.Lock()
        self.ended = threading.Event()  # the person stopped the agent

    def look(self) -> dict[str, Any]:
        """Beat for the agent as a whole, and hand out what waits for it."""
        with self.changed:
            busy = bool(self.queues)
        # The orchestrator's own session says what the agent does; the sessions of the others say it for their spec.
        state = {} if busy and me()["role"] == "orchestrator" else {"state": "working" if busy else "waiting", "activity": ""}
        return self.tell("", **state)

    def tell(self, talk: str, **state: Any) -> dict[str, Any]:
        """Beat for one conversation, or with "" for the agent. Any beat may hand over what arrived meanwhile."""
        if not talk and me()["role"] != "orchestrator":
            state |= {"spec": "", "stage": "", "step": []}
        with self.beating:
            result = beat(argparse.Namespace(**({"step": None, "location": self.args.location, "interval": self.args.every, "talk": talk} | state)))
            waiting = arrived(result) if not talk else result["messages"]
        for message in waiting:
            self.hand(message)
        return result | {"handed": len(waiting)}

    def hand(self, message: dict[str, Any]) -> None:
        talk = talk_of(message)
        with self.changed:
            if talk in self.queues:
                self.queues[talk].append(message)
                return
            self.queues[talk] = [message]
        threading.Thread(target=self.work, args=(talk,), daemon=True).start()

    def work(self, talk: str) -> None:
        while True:
            with self.changed:
                if not self.queues[talk] or self.ended.is_set():
                    del self.queues[talk]
                    self.changed.notify_all()
                    break
                message = self.queues[talk].pop(0)
            try:
                answer(self, talk, message)
            except SystemExit as error:  # the dashboard could not be reached: the next message is tried again
                print(error, flush=True)
            except Exception as error:  # noqa: BLE001 - one conversation does not end the others
                print(f"{type(error).__name__}: {error}", flush=True)
        if self.until is None and not self.ended.is_set():  # else `until_done` looks, and nothing may arrive here once it has ended
            try:
                self.look()  # the agent may have nothing to do now
            except SystemExit:
                pass  # the next beat says it

    def seconds(self) -> int:
        """How long a call that starts now may take."""
        return self.args.timeout if self.until is None else max(1, int(self.until - time.monotonic()))

    def until_done(self) -> None:
        """Answer what waits, and what comes while something is being answered, then end."""
        while True:
            handed = self.look()["handed"]
            with self.changed:
                if not handed and not self.queues:
                    return
                self.changed.wait_for(lambda: not self.queues, self.args.every)

    def stop(self) -> None:
        self.ended.set()
        with self.changed:
            for child in self.running.values():
                child.terminate()


# What a Codex session is told once, beside the rules above: Codex does not load the plugin's roles.
IN_CODEX = """Before anything else, read `{root}/{work}` and follow it: it is your role. The plugin's folder is `{root}`; `rules/products.md` in it says how skills and roles are called in Codex, which you run in. """

UPDATED = """The plugin was updated to {version} since this session began. Its folder is now `{root}`; do not read files of the version before. Before anything else, read `{root}/{work}` and follow it in place of the text of your role that you have. """


def fetched() -> Path:
    """Where the command from the dashboard puts the plugin's repository, for this script and for Codex to read."""
    return own_folder() / "plugin" / "plugin"


def plugin_root(codex: str) -> str:
    """The folder of the plugin: around this script, or, for the copy in `.sdd`, what the setup command fetched, or
    where Codex has it from. Nothing has to be installed in Codex, which knows no plugin of one project only."""
    import subprocess

    root = Path(__file__).resolve().parent.parent
    if (root / "agents").is_dir():
        return root.as_posix()
    if (fetched() / "agents").is_dir():
        return fetched().as_posix()
    listed = subprocess.run([codex, "plugin", "list", "--json"], capture_output=True, text=True, encoding="utf-8", timeout=60, check=False)  # noqa: S603
    try:
        return next(Path(one["source"]["path"]).as_posix() for one in json.loads(listed.stdout)["installed"] if one["name"] == "sdd")
    except (ValueError, KeyError, StopIteration):
        sys.exit("The plugin's files are not on this machine. Run the command from the dashboard's agents page.")


def codex_said(events: str) -> tuple[str, str]:
    """The session's id and its last words, from what `codex exec --json` prints."""
    name = text = ""
    for line in events.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        item = event.get("item") or {}
        if event.get("type") == "thread.started":
            name = event["thread_id"]
        elif event.get("type") == "item.completed" and item.get("type") == "agent_message":
            text = item["text"].strip()
    return name, text


PRODUCTS = {"claude": "Claude Code", "codex": "Codex"}
SIGN_IN = {"claude": (("auth", "status"), ("auth", "login")), "codex": (("login", "status"), ("login",))}
SAID_SIGNED_OUT = re.compile(r"\s*(?:Not logged in|Login expired|OAuth token|Invalid API key|Please run /login|API Error: 401)[^\n]{0,300}\s*")  # as all of an answer
SIGNED_OUT = re.compile(r"/login\b|codex login|(?:sign|log) in again", re.IGNORECASE)  # what the two say when a sign-in has ended


def program_signed_in(program: str) -> bool:
    """Whether Claude Code or Codex says that it is signed in. Only its exit code is looked at."""
    import shutil
    import subprocess

    try:
        return not subprocess.run([shutil.which(program) or program, *SIGN_IN[program][0]], stdin=subprocess.DEVNULL, capture_output=True, timeout=60, check=False).returncode  # noqa: S603
    except (OSError, subprocess.SubprocessError):
        return False


def program_sign_in(program: str, say: Any, ended: bool = False, wait: float = 600) -> bool:
    """See that Claude Code or Codex is signed in. When it is not (or its sign-in has `ended`), its own sign-in opens
    the browser, once for all agents of this machine. The sign-in stays between the person and that program."""
    import shutil
    import subprocess

    if not ended and program_signed_in(program):
        return True
    until = time.monotonic() + wait
    file = own_folder() / f"sign-in-{program}.lock"
    file.parent.mkdir(parents=True, exist_ok=True)
    lock = hold(file)
    if not lock:  # another agent has the browser open: its sign-in is this one's too
        while time.monotonic() < until:
            time.sleep(2)
            if lock := hold(file):
                lock.close()
                return program_signed_in(program)
        return False
    command = " ".join((program, *SIGN_IN[program][1]))
    say(f"{PRODUCTS[program]} is not signed in. Allow it in the browser that opens now. (If none opens, run `{command}` in another terminal.)")
    child = None
    try:
        child = subprocess.Popen([shutil.which(program) or program, *SIGN_IN[program][1]], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
        look = time.monotonic() + 5
        while time.monotonic() < until and child.poll() is None:
            time.sleep(0.5)
            if not ended and time.monotonic() > look:  # it may have been done in another terminal
                look = time.monotonic() + 5
                if program_signed_in(program):
                    break
        done = child.poll() == 0 or program_signed_in(program) and not ended
    except OSError:
        done = False
    finally:
        if child and child.poll() is None:
            if os.name == "nt":  # the program is below a .cmd, which would end alone
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True, check=False)  # noqa: S603, S607
            else:
                child.terminate()
            child.wait()
        lock.close()
    say(f"{PRODUCTS[program]} is signed in." if done else f"{PRODUCTS[program]} is still not signed in.")
    return done


def codex_ready() -> None:
    import shutil
    import subprocess

    found = shutil.which("codex")
    if not found:
        sys.exit("The `codex` command was not found on this machine: install Codex CLI, then run this again.")
    if subprocess.run([found, "login", "status"], capture_output=True, check=False).returncode:  # noqa: S603
        sys.exit("Codex is not signed in on this machine: run `codex login`, then this again.")


def codex_folders() -> list[str]:
    """Where a Codex session may write beside the project's folder: the specs' worktrees (`rules/workspace.md`),
    and the person's sign-in to the dashboard, which the client renews. In a container there is no such sign-in,
    and Codex's own settings name the folders."""
    api = json.loads((me()["folder"] / "agent.json").read_text(encoding="utf-8"))["api"]
    if not logged_in(api):
        return []
    main = main_checkout() or Path.cwd()
    folders = [login_file(api).parent, main.with_name(f"{main.name}.worktrees")]
    # In single quotes: codex.cmd, which Windows has, passes double quotes on wrongly.
    listed = ", ".join(json.dumps(str(folder)) if "'" in str(folder) else f"'{folder}'" for folder in folders)
    return ["--config", f"sandbox_workspace_write.writable_roots=[{listed}]"]


def in_short(text: str) -> str:
    """One line of a comment, for the terminal."""
    line = " ".join(text.split())
    return line if len(line) <= 100 else f"{line[:100]}…"


def answer(talks: Talks, talk: str, message: dict[str, Any]) -> None:
    """Give one message to the Claude Code (or Codex) session of its conversation, and post what it prints where the message came from."""
    import shutil
    import subprocess
    import uuid

    args, agent, folder = talks.args, me(), kept_in(talk)
    where = message.get("ticket") or ""
    print(f"<- {where} ({message.get('by', '')}): {in_short(message['text'])}", flush=True)
    counted = folder / "runs.json"  # on disk: `--until-done` is a new process each time
    try:
        recent = [at for at in json.loads(counted.read_text(encoding="utf-8")) if at > time.time() - 3600]
    except (OSError, ValueError):
        recent = []
    counted.write_text(json.dumps([*recent, time.time()]), encoding="utf-8")
    program = "codex" if args.codex else "claude"
    found = shutil.which(program)
    if len(recent) >= args.limit:
        text = f"Stopped: called {args.limit} times within an hour. To go on, call again later."
    elif not found:
        text = f"Could not run: the `{program}` command was not found on this machine."
    else:
        role = agent["role"] or ""
        client = client_of(agent)
        session = folder / "session"
        resumed = session.exists()
        # The orchestrator's role is a skill; the other roles are what `--agent` starts below.
        skill = "Before anything else, load the skill of the plugin `sdd` that makes a session the orchestrator, and follow it. " if role == "orchestrator" and not resumed else ""
        work = "skills/orchestration/SKILL.md" if role == "orchestrator" else f"agents/{role}.md"
        # A resumed session keeps the text of its role from when it began, also after an update of the plugin.
        root, version, began = None, "", folder / "plugin"
        try:
            root = Path(plugin_root(found)) if args.codex else next(iter(claude_roots(found, Path.cwd())), None)
            version = version_of(root) if root else ""
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            pass  # it works with what it has
        except SystemExit:  # Codex, and no plugin on this machine
            if not resumed:
                raise
        newer = bool(resumed and role and version and not (began.exists() and began.read_text(encoding="utf-8") == version))
        if args.codex:
            skill = "" if resumed else IN_CODEX.format(root=root.as_posix() if root else "", work=work)
        if newer:
            skill = UPDATED.format(root=root.as_posix(), work=work, version=version)
        fresh = "" if resumed or not where else f"This session is new: first run `{client} ticket {where} --all`, which prints the notes kept on the issue and its comments. "
        prompt = CALLED.format(name=agent["name"], role=role, project=agent["project"], fresh=skill + fresh, client=client, alone=ALONE.format(where=where) if talk and where else "",
                               where=where or "(a message)", pictures=TO_SHOW, by=message.get("by") or "a user", text=message["text"], what=message.get("what") or "comment")  # fmt: skip
        if not resumed and not args.codex:  # Codex names its session itself
            session.write_text(str(uuid.uuid4()), encoding="utf-8")
        command = [found, "-p", "--permission-mode", args.permission_mode]
        # What the prompt tells it to run, the pictures of comments, and the plugin's own files (of all its versions:
        # Claude Code keeps each in a folder named after it, and a resumed session may still name the one before).
        command += ["--allowedTools", *may_call(client, "ticket", "agents", "committed"), may_read(agent["folder"] / "images")]
        command += [may_read(root.parent if root.name == version else root)] if root else []
        command += ["--agent", f"sdd:{role}"] if role in ("spec-manager", "implementer", "validator", "reflector") else []
        command += [] if args.codex else ["--resume" if resumed else "--session-id", session.read_text(encoding="utf-8").strip()]
        # The model its owner chose on the dashboard. A resumed session keeps the model it had, so a choice that was
        # taken back is said once more, until a call with it went well.
        chosen, used = talks.tell(talk, state="working", activity=where, **({"spec": message["spec"]} if talk and message.get("spec") else {})), folder / "model"
        if talk:
            talks.look()  # the agent works
        model, effort = chosen.get("model") or "", chosen.get("effort") or ""  # the effort is said at every call: no session keeps it
        if model:
            used.write_text(model, encoding="utf-8")
        if model or (resumed and used.exists()):
            command += ["--model", model or "default"]
        command += ["--effort", effort] if effort else []
        if args.codex:  # it writes in the project's folder only, and its own reviewer decides on what goes beyond
            command = [found, "exec", *(["resume", "--approvals-reviewer", "auto-review"] if resumed else ["--approve-for-me"]), "--json", "--skip-git-repo-check"]
            command += ["--config", "sandbox_mode=workspace-write", "--config", "sandbox_workspace_write.network_access=true"]  # said again: a resumed session forgets the network
            command += codex_folders()
            command += (["--model", model] if model else []) + (["--config", f"model_reasoning_effort={effort}"] if effort else []) + ([session.read_text(encoding="utf-8").strip()] if resumed else []) + ["-"]
        busy = threading.Event()

        def keep() -> None:  # stay alive on the dashboard, and keep what arrives, while the session works
            while not busy.wait(args.every):
                try:
                    talks.tell(talk)
                except SystemExit:
                    pass

        threading.Thread(target=keep, daemon=True).start()
        signed_out = signed_in = False
        try:
            done = ran(talks, talk, command, prompt)
            said = done.stdout.strip()
            if args.codex:
                name, said = codex_said(said)
                if name:
                    session.write_text(name, encoding="utf-8")
            text = said or f"No answer could be made.\n\n{done.stderr.strip()[-500:]}"
            signed_out = bool(SAID_SIGNED_OUT.fullmatch(said)) or done.returncode != 0 and (bool(SIGNED_OUT.search(f"{said}\n{done.stderr}")) or not program_signed_in(program))
            if signed_out:  # what the program says about it is no answer
                if not resumed:
                    session.unlink(missing_ok=True)
                # Where nobody sits (a container), and after one sign-in for this message, no browser is opened.
                if not args.until_done and not message.get("again"):
                    signed_in = program_sign_in(program, lambda line: print(line, flush=True), ended=program_signed_in(program))
                text = f"Could not answer: {PRODUCTS[program]} is not signed in on {machine()}. Sign in there, then call again."
            elif done.returncode != 0 and not said:
                session.unlink(missing_ok=True)  # the next call starts a new session
            elif done.returncode == 0:
                if version:
                    began.write_text(version, encoding="utf-8")
                if not model:
                    used.unlink(missing_ok=True)
        except subprocess.TimeoutExpired:
            text = f"Stopped: the work reached its limit of time. What was done so far is still there; call again to go on."
        except OSError as error:
            text = f"No answer could be made ({error})."
        busy.set()
        if signed_in:
            return answer(talks, talk, message | {"again": True})
        talks.tell(talk, state="waiting", activity="")
    if text.strip() in ("-", ""):
        print("-> (no answer needed)", flush=True)
    elif where:
        call("POST", "/agent/tickets", {"ref": where, "comment": send_pictures(text, where)})
    else:
        call("POST", "/agent/messages", {"text": text})
    print(f"-> {in_short(text)}", flush=True)


def ran(talks: Talks, talk: str, command: list[str], prompt: str) -> Any:
    """Run the conversation's program to its end. What it runs in turn knows from `SDD_TALK` which conversation it is."""
    import subprocess

    limit, around = talks.seconds(), os.environ | {"SDD_TALK": talk}
    with subprocess.Popen(command, env=around, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8") as child:  # noqa: S603
        talks.running[talk] = child
        try:
            out, err = child.communicate(prompt, timeout=limit)
        except BaseException:
            child.kill()
            raise
        finally:
            talks.running.pop(talk, None)
    if child.returncode and talks.ended.wait(1):  # Ctrl+C reaches it before this script: that is no answer
        raise SystemExit("Stopped.")
    return subprocess.CompletedProcess(command, child.returncode, out, err)


def this_script() -> str:
    """Which version of this script runs, to tell an older one by."""
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def end_with_window() -> None:
    """End this listener when the `up` that started it is gone, however it ended: it holds the other end of stdin."""
    try:
        while os.read(0, 1024):
            pass
    except OSError:
        pass
    try:
        beat(argparse.Namespace(state="stopped", activity="", step=None))
    finally:
        os._exit(1)  # the main thread may be waiting for a session, which nothing would interrupt


def listen(args: argparse.Namespace) -> None:
    """Be the agent without a conversation: each message and each answer goes to a Claude Code (`claude -p`) or Codex session
    of the agent, the orchestrator's one or the one of its spec."""
    os.environ.pop("SDD_TALK", None)
    args.once, talks = False, Talks(args)
    if args.until_done:  # where something else starts the agent when a message has come
        return talks.until_done()
    if args.codex:
        codex_ready()
    args.location = args.location or machine()  # not what the last beat said: Windows and a WSL can share this folder
    (me()["folder"] / "listening.json").write_text(json.dumps({"pid": os.getpid(), "script": this_script()}), encoding="utf-8")
    if os.environ.pop("SDD_WINDOW", ""):
        threading.Thread(target=end_with_window, daemon=True).start()
    print(f"Listening as {me()['name']}. Leave this window open; Ctrl+C stops.", flush=True)
    watch(args, talks)


def join(args: argparse.Namespace) -> None:
    """Connect one agent made on the dashboard, on its owner's sign-in (`login`, once per machine), and
    keep it in this project."""
    import shutil

    api = args.api.strip().rstrip("/")
    local = urllib.parse.urlsplit(api).hostname in ("localhost", "127.0.0.1")
    if not logged_in(api) and not local:
        sys.exit("Nobody is signed in to this dashboard on this machine. Run `sdd_agent.py login` first, with the values the agent's card gives.")
    base = home(make=True)
    assert base is not None  # noqa: S101
    for left in base.glob("agents/joining-*"):  # a `join` of an earlier version that was stopped halfway
        shutil.rmtree(left, ignore_errors=True)
    first = {"state": "stopped", "activity": "", "location": machine()}  # known, but nobody listens yet
    out = call("POST", "/agent/heartbeat", first | ({"repo": repo} if (repo := origin()) else {}), api, args.agent)
    who = {name: out.get(name) for name in ("id", "name", "role", "project")}
    folder = base / "agents" / out["id"]  # joined before: what the agent knew stays
    folder.mkdir(parents=True, exist_ok=True)
    (base / ".gitignore").write_text(LOCAL, encoding="utf-8")
    if out["messages"]:  # nobody listens yet: the first beat of the joined agent hands them over
        (folder / "early.json").write_text(json.dumps(out["messages"], ensure_ascii=False), encoding="utf-8")
    (folder / "agent.json").write_text(json.dumps({"api": api} | who), encoding="utf-8")
    here = Path(__file__).resolve()
    copy = base / "sdd_agent.py"  # so that every later command is the same line on every machine
    text = here.read_bytes()
    if not copy.is_file() or copy.read_bytes() != text:  # not again for each agent: one that starts reads it now
        copy.write_bytes(text)
    print(f"Joined as {who['name']} (agent {who['id']}, {who['role']}) of project {who['project']}. Kept in {folder}.")
    print(f"From now on: python {copy.relative_to(base.parent)} --as {who['id']} <command>")


def hold(file: Path) -> Any:
    """The lock on a file while this process lives, or None when another one has it. The system frees it."""
    handle = file.open("a+", encoding="utf-8")
    try:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        return None
    return handle


def places() -> Path:
    """Where this machine keeps which folder a project of a dashboard is in, for the dashboard's button."""
    return own_folder() / "projects.json"


def keep_path() -> None:
    """Keep where the terminal of `setup` finds programs, for the dashboard's button: a window that a browser opens
    has neither what a shell's profile adds nor what was installed since the browser started. A folder that stands
    for another one is kept as both: fnm makes one for each terminal."""
    folders = [folder for folder in os.environ.get("PATH", "").split(os.pathsep) if folder and os.path.isabs(folder) and os.path.isdir(folder)]
    both = dict.fromkeys(way for folder in folders for way in (folder, os.path.realpath(folder)))
    try:
        own_folder().mkdir(parents=True, exist_ok=True)
        (own_folder() / "path.json").write_text(json.dumps(list(both), ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def widen_path() -> None:
    """Look for programs also where Windows says now, where `setup` found them, and where installers put them."""
    more: list[str] = []
    if os.name == "nt":
        import winreg

        for root, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"), (winreg.HKEY_CURRENT_USER, "Environment")):
            try:
                with winreg.OpenKey(root, key) as opened:
                    more += os.path.expandvars(winreg.QueryValueEx(opened, "Path")[0]).split(os.pathsep)
            except OSError:
                pass
    try:
        more += json.loads((own_folder() / "path.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    more.append(str(Path.home() / ".local" / "bin"))
    if os.name == "nt":
        for name, folders in (
            ("APPDATA", (r"npm", r"fnm\aliases\default")),
            ("LOCALAPPDATA", (r"Programs\OpenAI\Codex\bin", r"Volta\bin", r"pnpm", r"Microsoft\WinGet\Links")),
            ("USERPROFILE", (r"scoop\shims", r".bun\bin")),
            ("ProgramFiles", (r"nodejs",)),
        ):
            if top := os.environ.get(name):
                more += [os.path.join(top, folder) for folder in folders]
    had = os.environ.get("PATH", "").split(os.pathsep)
    known = {os.path.normcase(folder.rstrip("\\/")) for folder in had}
    for folder in more:
        plain = os.path.normcase(folder.rstrip("\\/"))
        if plain and plain not in known and os.path.isdir(folder):
            known.add(plain)
            had.append(folder)
    os.environ["PATH"] = os.pathsep.join(had)


def place(site: str, project: str) -> str:
    return f"{urllib.parse.urlsplit(site).netloc.lower()}/{project}"


def known_places() -> dict[str, dict[str, str]]:
    try:
        return json.loads(places().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def setup(args: argparse.Namespace) -> None:
    """What the command from the dashboard runs, in any folder: sign in, find the project's folder, give the project
    the plugin, and start its agents, or the one that is named. It also keeps the folder, for the dashboard's button."""
    args.api, args.site = args.api.strip().rstrip("/"), args.site.strip().rstrip("/")
    if not fetched().is_dir():
        sys.exit("The plugin's files are not on this machine. Run the setup command from the dashboard's agents page.")
    sign_in(args)
    page = my_page(args)
    agents = page["agents"]
    os.chdir(folder_of(args, {one["id"] for one in agents}, page.get("repos") or []))
    print(f"Folder: {Path.cwd()}", flush=True)
    if args.agent:
        agents = [one for one in agents if one["id"] == args.agent]
        if not agents:
            sys.exit(f"The agent {args.agent} is not an agent of yours in {args.project} that runs on your own machine.")
    if any(one["engine"] != "codex" and here(one) for one in agents) or args.agent and agents[0]["engine"] != "codex":
        try:
            install(args.source)
        except SystemExit as error:
            if not args.from_link:
                raise
            print(f"{error}\nThe plugin of Claude Code could not be updated; going on with the one that is there.", flush=True)
    everywhere()
    if args.agent:
        return alone(args, agents[0])
    file = places()
    file.parent.mkdir(parents=True, exist_ok=True)
    kept_here = {"api": args.api, "site": args.site, "usage_key": args.usage_key, "folder": str(Path.cwd()), "source": args.source}
    file.write_text(json.dumps(known_places() | {place(args.site, args.project): kept_here}, ensure_ascii=False, indent=2), encoding="utf-8")
    up(args)


def my_page(args: argparse.Namespace) -> dict[str, Any]:
    """The agents the person owns in the project, but those in the cloud, and the project's repositories."""
    return call("GET", f"/agent/mine?project={urllib.parse.quote(args.project)}", api=args.api)


def folder_of(args: argparse.Namespace, agents: set[str], repos: list[str]) -> Path:
    """The project's folder on this machine, without asking: this one when it is a repository or holds agents, else
    the one of the last start, else what is found below the home folder, else a new one."""
    here = Path.cwd()
    if not same_folder(here, Path.home()):
        base = home()
        if base and base.is_dir():
            return base.parent
        if main_checkout():
            return here
    last = known_places().get(place(args.site, args.project), {}).get("folder")
    if last and Path(last).is_dir() and not same_folder(last, Path.home()):
        return Path(last)
    return found_below_home(agents, repos) or new_folder(args.project, repos)


def found_below_home(agents: set[str], repos: list[str]) -> Path | None:
    """The folder where one of the agents was joined last, else the nearest clone of one of the repositories."""
    names = {repo.lower() for repo in repos}
    joined: list[tuple[float, Path]] = []
    clone = None
    until, level = time.monotonic() + 15, [Path.home()]
    for _ in range(6):  # level by level, and not into repositories: the rest of a disk is not searched
        below: list[Path] = []
        for folder in level:
            if time.monotonic() > until:
                break
            is_home = folder == Path.home()
            for agent in agents if not is_home else ():
                try:
                    joined.append(((folder / ".sdd" / "agents" / agent / "agent.json").stat().st_mtime, folder))
                except OSError:
                    pass
            try:
                config = folder / ".git" / "config"
                if not is_home and config.is_file():
                    urls = re.findall(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?\s*$", config.read_text(encoding="utf-8", errors="replace"), re.MULTILINE)
                    if not clone and names & {url.lower() for url in urls}:
                        clone = folder
                    continue
                with os.scandir(folder) as entries:
                    below += [Path(one.path) for one in entries if one.name[0] not in ".$" and one.name.lower() not in ("appdata", "library", "node_modules") and one.is_dir(follow_symlinks=False)]
            except OSError:
                continue
        level = below
    return max(joined)[1] if joined else clone


def new_folder(project: str, repos: list[str]) -> Path:
    """A folder for a project this machine has nothing of: a clone when it has one repository, else an empty one."""
    import subprocess

    folder = Path.home() / "sdd" / re.sub("[^A-Za-z0-9-]", "_", project)
    if folder.is_dir():
        return folder
    folder.parent.mkdir(exist_ok=True)
    if len(repos) == 1:
        quiet = os.environ | {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}  # nothing is asked here
        done = subprocess.run(["git", "clone", "-q", f"https://github.com/{repos[0]}.git", str(folder)], env=quiet, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", check=False)  # noqa: S603, S607
        if done.returncode == 0:
            return folder
        print(f"{repos[0]} could not be cloned, so the folder starts empty: {done.stdout.strip()}", flush=True)
    folder.mkdir(exist_ok=True)
    return folder


def here(agent: dict[str, Any]) -> bool:
    """Whether the agent is this machine's to start with the others: it never ran, or ran here last. One that ran
    somewhere else (another machine, a conversation on the web) moves here only by its own command. Windows and its
    WSLs are one machine."""
    return (agent.get("location") or machine()).split()[0] == socket.gethostname() or agent["id"] in {one["id"] for one in kept()}


def ask_claude(*command: str, folder: Path) -> str:
    """What `claude plugin <command>` prints, shown here too unless it is a list. Ends this program when it fails."""
    import shutil
    import subprocess

    done = subprocess.run([shutil.which("claude") or "claude", "plugin", *command], cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", check=False)  # noqa: S603
    if done.returncode:
        print(done.stdout.strip(), flush=True)
    elif command[0] != "list" and isinstance(sys.stdout, Logged):  # long, and nothing to act on
        sys.stdout.file.write(done.stdout)
    if done.returncode:
        sys.exit(f"Failed (exit code {done.returncode}): claude plugin {' '.join(command)}")
    return done.stdout


def install(source: str) -> None:
    """The plugin for Claude Code, in this project only, or its newest version when it is there."""
    import shutil

    if not shutil.which("claude"):
        return print("The `claude` command was not found on this machine: agents that run with Claude Code cannot start.", flush=True)
    market = json.loads((fetched().parent / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))["name"]
    ask_claude("marketplace", "add", source, "--scope", "project", folder=Path.cwd())
    ask_claude("marketplace", "update", market, folder=Path.cwd())
    ask_claude("install", f"sdd@{market}", "--scope", "project", folder=Path.cwd())
    ask_claude("update", f"sdd@{market}", "--scope", "project", folder=Path.cwd())


def same_folder(one: Any, other: Any) -> bool:
    return bool(one and other) and os.path.normcase(os.path.realpath(one)) == os.path.normcase(os.path.realpath(other))


def everywhere() -> None:
    """Take back what an earlier command did when it ran in the home folder: it installed the plugin "for the project"
    there, and the settings of that folder are those of every project. What Codex has stays as it is, and is told:
    the person may want it."""
    import shutil

    try:
        listed = json.loads(ask_claude("list", "--json", folder=Path.home())) if shutil.which("claude") else []
    except ValueError:
        listed = []
    for one in listed:
        if str(one.get("id")).startswith("sdd@") and one.get("scope") == "project" and same_folder(one.get("projectPath"), Path.home()):
            ask_claude("uninstall", one["id"], "--scope", "project", folder=Path.home())
    file = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "config.toml"
    try:
        found = re.search(r'\[plugins\."(sdd@[^"]+)"\]\s*enabled\s*=\s*true', file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if found:
        print(f"Note: Codex has the plugin on in all your projects, which the agents do not need. To end that: codex plugin remove {found.group(1)}", flush=True)


def alone(args: argparse.Namespace, agent: dict[str, Any]) -> None:
    """One agent in this terminal."""
    import shutil
    import signal
    import subprocess

    join(argparse.Namespace(api=args.api, agent=agent["id"]))
    base = home()
    assert base is not None  # noqa: S101
    program = "codex" if agent["engine"] == "codex" else "claude"
    if shutil.which(program) and not program_sign_in(program, lambda line: print(line, flush=True)):
        sys.exit(1)
    signal.signal(signal.SIGINT, lambda *_: None)  # Ctrl+C is for `listen`, which ends by it
    listener = [sys.executable, str(base / "sdd_agent.py"), "--as", agent["id"], "listen", *(["--codex"] if agent["engine"] == "codex" else [])]
    child = subprocess.Popen(listener, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")  # noqa: S603
    for line in child.stdout or ():
        print(line, end="", flush=True)
    sys.exit(child.wait())


class Logged:
    """The terminal, and what it shows in `start.log` of `own_folder` too: a window that closed leaves the reason there."""

    def __init__(self, stream: Any, file: Any) -> None:
        self.stream, self.file = stream, file

    def write(self, text: str) -> int:
        try:
            self.file.write(text)
            self.file.flush()
        except OSError:
            pass
        return self.stream.write(text)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.stream, name)


def log(command: str) -> None:
    file = own_folder() / "start.log"
    try:
        file.parent.mkdir(parents=True, exist_ok=True)
        old = file.is_file() and file.stat().st_size > 1_000_000
        kept_open = file.open("w" if old else "a", encoding="utf-8", errors="replace")
        kept_open.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} {command}, Python {sys.version.split()[0]} on {sys.platform}, in {Path.cwd()}\n")
    except OSError:
        return
    sys.stdout, sys.stderr = Logged(sys.stdout, kept_open), Logged(sys.stderr, kept_open)


def sign_in(args: argparse.Namespace) -> None:
    if urllib.parse.urlsplit(args.api).hostname not in ("localhost", "127.0.0.1"):  # nothing checks a sign-in there
        login(argparse.Namespace(api=args.api, site=args.site, usage_key=args.usage_key, again=False, no_browser=False, wait=600, sign_in="", client="", quiet=True))


def claude_roots(command: str, folder: Any) -> list[Path]:
    """The folders of the plugin that Claude Code has for a project, the project's own first."""
    import subprocess

    listed = json.loads(subprocess.run([command, "plugin", "list", "--json"], cwd=folder, capture_output=True, text=True, encoding="utf-8", timeout=60, check=False).stdout)  # noqa: S603
    mine = [one for one in listed if one["id"].startswith("sdd@") and (one.get("scope") == "user" or same_folder(one.get("projectPath"), folder))]
    return [Path(one["installPath"]) for one in sorted(mine, key=lambda one: one.get("scope") == "user")]


def version_of(root: Path) -> str:
    return str(json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"])


def installed(folder: str) -> Path:
    """This script in the newest plugin that Claude Code or Codex has for the folder: updates of the plugin arrive there."""
    import shutil
    import subprocess

    found = [((0,), Path(__file__).resolve())]
    try:
        version = json.loads((fetched() / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        found.append((tuple(int(part) for part in version.split(".")), fetched() / "scripts" / "sdd_agent.py"))
    except (OSError, ValueError, KeyError):
        pass
    for program in ("claude", "codex"):
        if not (command := shutil.which(program)):
            continue
        try:
            if program == "codex":
                listed = json.loads(subprocess.run([command, "plugin", "list", "--json"], cwd=folder, capture_output=True, text=True, encoding="utf-8", timeout=60, check=False).stdout)  # noqa: S603
                roots = [one["source"]["path"] for one in listed["installed"] if one["name"] == "sdd"]
            else:
                roots = claude_roots(command, folder)
            for root in map(Path, roots):
                version = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
                script = root / "scripts" / "sdd_agent.py"
                if script.is_file():
                    found.append((tuple(int(part) for part in version.split(".")), script))
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            continue
    return max(found)[1]


def fetch(source: str) -> None:
    """The newest version of the plugin's repository, in the place the command from the dashboard put it. Without a
    connection to it, the version that is there stays."""
    import subprocess

    address = f"https://github.com/{source}.git" if re.fullmatch(r"[\w.-]+/[\w.-]+", source) else source
    for step in (["fetch", "-q", "--depth", "1", address, "HEAD"], ["reset", "-q", "--hard", "FETCH_HEAD"]):
        try:
            done = subprocess.run(["git", "-C", str(fetched().parent), *step], env=os.environ | {"GIT_TERMINAL_PROMPT": "0"}, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=120, check=False)  # noqa: S603, S607
            why = done.stdout.strip() if done.returncode else ""
        except (OSError, subprocess.SubprocessError) as error:
            why = str(error)
        if why:
            return print(f"The plugin could not be updated; going on with the one that is there. {why}", flush=True)


def scripts_running() -> list[tuple[int, str]]:
    """The processes of this script on this machine, but this one: id and command line."""
    import subprocess

    try:
        if os.name == "nt":
            asked = "[Console]::OutputEncoding = [Text.Encoding]::UTF8; Get-CimInstance Win32_Process -Filter \"Name LIKE 'py%'\" | ForEach-Object { \"$($_.ProcessId) $($_.CommandLine)\" }"
            command = ["powershell", "-NoProfile", "-NonInteractive", "-Command", asked]
        else:
            command = ["ps", "-ww", "-u", str(os.getuid()), "-o", "pid=,args="]
        listed = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, check=False).stdout  # noqa: S603
    except (OSError, subprocess.SubprocessError):
        return []
    found = [line.strip().partition(" ") for line in listed.splitlines() if re.search(r"\bpy\S*\W.*sdd_agent\.py\b", line, re.IGNORECASE)]
    return [(int(pid), line) for pid, _, line in found if pid.isdigit() and int(pid) != os.getpid()]


def stop_process(pid: int) -> None:
    """End a process of this script with what it started."""
    import signal
    import subprocess

    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True, timeout=30, check=False)  # noqa: S603, S607
            return
        os.kill(pid, signal.SIGINT)
        until = time.monotonic() + 20
        while time.monotonic() < until:
            os.kill(pid, 0)
            time.sleep(0.2)
        os.kill(pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        pass  # gone


def is_newest(file: Path, pid: int) -> bool:
    """Whether the process that wrote `file` runs the version of this one."""
    try:
        kept_there = json.loads(file.read_text(encoding="utf-8"))
        return kept_there["pid"] == pid and kept_there["script"] == this_script()
    except (OSError, ValueError, KeyError):
        return False


def open_link(args: argparse.Namespace) -> None:
    """What a `sdd://start/<dashboard>/<project>` link runs, in a window of its own. Any page can hold such a link, so
    it only names a project that `setup` kept on this machine; everything else comes from there."""
    import signal
    import subprocess

    asked = re.fullmatch(r"sdd://start/([^/?#]+)/([^/?#]+)/?", args.url)
    known = known_places().get(f"{asked.group(1).lower()}/{asked.group(2)}") if asked else None
    code = 1
    if not known:
        print("This project is not set up on this machine. Run the setup command from the dashboard's agents page.")
    elif not Path(known["folder"]).is_dir():
        print(f"The project's folder is gone: {known['folder']}. Run the setup command from the dashboard's agents page in its new place.")
    else:
        print(f"Starting the agents of {asked.group(2)} in {known['folder']}", flush=True)
        signal.signal(signal.SIGINT, lambda *_: None)  # Ctrl+C is for `up`, which ends by it
        door = ["--api", known["api"], "--site", known["site"], "--usage-key", known["usage_key"], "--project", asked.group(2)]
        if source := known.get("source"):  # the same as the command does, so that the button starts the newest version too
            fetch(source)
            command = [sys.executable, str(fetched() / "scripts" / "sdd_agent.py"), "setup", *door, "--source", source, "--from-link"]
        else:
            command = [sys.executable, str(installed(known["folder"])), "up", *door]
        code = subprocess.Popen(command, cwd=known["folder"]).wait()  # noqa: S603
    if code:  # the window closes with this process: leave the reason to read
        try:
            input("Press Enter to close this window.")
        except (EOFError, KeyboardInterrupt):
            pass
    sys.exit(code)


INSTALLERS = {"claude": "https://code.claude.com/docs/en/setup", "codex": "https://developers.openai.com/codex/cli"}


def up(args: argparse.Namespace) -> None:
    """Run `listen` for every agent the person owns in the project and that runs on this machine, and keep them running."""
    import contextlib
    import io
    import shutil
    import subprocess

    args.api = args.api.strip().rstrip("/")
    sign_in(args)
    base = home(make=True)
    assert base is not None  # noqa: S101
    base.mkdir(exist_ok=True)
    window = base / f"up-{re.sub('[^A-Za-z0-9-]', '_', args.project)}.lock"
    lock = hold(window)
    if not lock:  # another window has them: one of an older version makes room
        project = re.compile(rf"sdd_agent\.py\W+(?:up|setup)\b.*--project\W+{re.escape(args.project)}(?![\w-])")
        for pid, line in scripts_running():
            if project.search(line) and f"--api {args.api}" in line.replace('"', "") and "--agent" not in line and not is_newest(window.with_suffix(".json"), pid):
                print("Another window runs these agents with an older version. It is stopped, and they start here.", flush=True)
                stop_process(pid)
        for _ in range(20):
            if lock := hold(window):
                break
            time.sleep(0.5)
    if not lock:
        sys.exit(f"The agents of {args.project} are started already, in another window on this machine.")
    window.with_suffix(".json").write_text(json.dumps({"pid": os.getpid(), "script": this_script()}), encoding="utf-8")
    running: dict[str, subprocess.Popen[str]] = {}
    begun: dict[str, float] = {}  # when an agent was last started
    due: dict[str, float] = {}  # when it may be started (again)
    failed: dict[str, int] = {}
    elsewhere: set[str] = set()
    left_out: set[str] = set()  # agents that ran on another machine
    missing: set[str] = set()  # agents whose program is not here
    signed: dict[str, bool | None] = {}  # whether a program is signed in; None while that is being seen to
    wanted: dict[str, dict[str, Any]] = {}

    def say(name: str, text: str) -> None:
        print(f"[{name}] {text}", flush=True)

    def pass_on(name: str, child: subprocess.Popen[str]) -> None:
        for line in child.stdout or ():
            if line.strip():
                say(name, "Ready." if line.startswith("Listening as ") else line.rstrip())

    def again(agent: str) -> None:
        wait = min(300, 5 * 2 ** failed.get(agent, 0))
        failed[agent] = failed.get(agent, 0) + 1
        due[agent] = time.monotonic() + wait
        say(wanted[agent]["name"], f"Trying again in {wait} seconds.")

    def runs_elsewhere(one: dict[str, Any]) -> bool:
        """Whether an agent that the dashboard saw a moment ago runs in another place or window. A listener of an
        older version on this machine, which a closed window can leave behind, is stopped."""
        if one.get("location") != machine():
            return True
        mine = re.compile(rf"sdd_agent\.py\W+--as\W+{re.escape(one['id'])}\W+(\w+)")
        busy = False
        for pid, line in scripts_running():
            if not (found := mine.search(line)) or found.group(1) not in ("listen", "watch"):
                continue
            if found.group(1) == "watch" or is_newest(base / "agents" / one["id"] / "listening.json", pid):
                busy = True
            else:
                say(one["name"], "An older listener is stopped.")
                stop_process(pid)
        return busy

    def see_to(program: str) -> None:
        signed[program] = program_sign_in(program, lambda line: print(line, flush=True))

    def start(one: dict[str, Any]) -> None:
        program = "codex" if one["engine"] == "codex" else "claude"
        if not shutil.which(program):
            widen_path()  # it may have been installed since
        if not shutil.which(program):
            due[one["id"]] = time.monotonic() + 30
            if one["id"] not in missing:
                missing.add(one["id"])
                say(one["name"], f"Not started: the `{program}` command was not found on this machine. Install it, and the agent starts here within 30 seconds: {INSTALLERS[program]}")
            return
        missing.discard(one["id"])
        if not signed.get(program):
            if program not in signed:  # beside this loop: the agents of the other program need not wait
                signed[program] = None
                threading.Thread(target=see_to, args=(program,), daemon=True).start()
            elif signed[program] is False:  # the browser was opened once; from now on only look
                signed.pop(program) if program_signed_in(program) else None
            due[one["id"]] = time.monotonic() + (1 if signed.get(program, None) is None else 30)
            return
        if one["id"] not in begun:
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    join(argparse.Namespace(api=args.api, agent=one["id"]))
            except SystemExit as error:
                say(one["name"], str(error))
                return again(one["id"])
        listener = [sys.executable, str(base / "sdd_agent.py"), "--as", one["id"], "listen", *(["--codex"] if program == "codex" else [])]
        child = subprocess.Popen(listener, env=os.environ | {"SDD_WINDOW": "1"}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")  # noqa: S603
        threading.Thread(target=pass_on, args=(one["name"], child), daemon=True).start()
        running[one["id"]], begun[one["id"]] = child, time.monotonic()

    print(f"The agents of {args.project} run in this window. Leave it open; Ctrl+C stops them all.", flush=True)
    try:
        look, first, told = 0.0, True, ""
        while True:
            if time.monotonic() >= look:  # an agent may have been added or deleted, or have stopped elsewhere
                look = time.monotonic() + 30
                try:
                    found = {one["id"]: one for one in my_page(args)["agents"]}
                    wanted = {agent: one for agent, one in found.items() if agent in begun or here(one)}
                    told = ""
                    for agent in found.keys() - wanted.keys() - left_out:
                        left_out.add(agent)
                        say(found[agent]["name"], f"Not started: it runs on {found[agent]['location']}. The command on its card starts it here.")
                except SystemExit as error:
                    if first:
                        raise
                    if str(error) != told:
                        told = str(error)
                        print(told, flush=True)
                if first and not wanted:
                    sys.exit(f"You have no agent in {args.project} that runs on your own machine. Add one on the dashboard.")
                first = False
                for agent in [agent for agent in running if agent not in wanted]:
                    running.pop(agent).terminate()
                for agent, one in wanted.items():
                    if agent in begun or not one["running"] or agent not in elsewhere and not runs_elsewhere(one):
                        elsewhere.discard(agent)
                    elif agent not in elsewhere:
                        elsewhere.add(agent)
                        say(one["name"], "Runs already. It is started here once it has stopped.")
            for agent, one in wanted.items():
                if agent in running and running[agent].poll() is not None:
                    say(one["name"], f"Ended (exit code {running.pop(agent).returncode}).")
                    if time.monotonic() - begun[agent] > 600:
                        failed.pop(agent, None)
                    again(agent)
                elif agent not in running and agent not in elsewhere and time.monotonic() >= due.get(agent, 0):
                    start(one)
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping.", flush=True)
        until = time.monotonic() + 15  # the listeners got the Ctrl+C too, and tell the dashboard
        try:
            for child in running.values():
                child.wait(max(0.1, until - time.monotonic()))
        except (KeyboardInterrupt, subprocess.TimeoutExpired):
            pass
    finally:
        for child in running.values():
            if child.poll() is None:
                child.terminate()
        lock.close()


def print_tree(page: dict[str, Any]) -> None:
    """Where a ticket stands: its parent, its parts, what comes before it, and a split that waits."""
    ticket = page["ticket"]
    key = ticket["project"]

    def line(one: dict[str, Any]) -> str:
        after = ", ".join(f"{key}-{number}" for number in one.get("depends") or [])
        return f"{key}-{one['number']}: {one['summary']} [{one['status']}]" + (f", after {after}" if after else "")

    if parent := page.get("parent"):
        print(f"part of {line(parent)}")
    if before := [one for one in page.get("beside") or [] if one["number"] in (ticket.get("depends") or [])]:
        print("after " + "; ".join(line(one) for one in before))
    if parts := page.get("parts"):
        print("parts:")
        for one in parts:
            print(f"  {line(one)}" + (f" (spec {one['planned']})" if one.get("planned") else ""))
    if page.get("split"):
        print(f"a proposal to split it waits for a person's approval (by {page['split'].get('by', '')})")


# ---- timing commands ----

LISTED = ("test", "coverage", "mutation", "function_size")  # the commands of a target
PLUGIN_SCRIPTS = ("sdd_lean.py", "sdd_mutate.py")
TEST_SECONDS = 10.0  # how long one test run should take at most, when the target does not say


def scalar(text: str) -> str:
    text = text.strip()
    if text[:1] == "'" and text[-1:] == "'" and len(text) > 1:
        return text[1:-1].replace("''", "'")
    if text[:1] == '"':
        try:
            return str(json.loads(text))
        except ValueError:
            return text.strip('"')
    return text


def pieces(text: str) -> Iterator[tuple[str, bool]]:
    """The characters of a line of YAML, each with whether it stands inside quotes. Ends at a comment."""
    quote = ""
    for at, char in enumerate(text):
        if quote:
            quote = "" if char == quote and (quote == "'" or text[at - 1] != "\\") else quote
            yield char, True
        elif char in "'\"" and (at == 0 or text[at - 1] in " ,[:"):
            quote = char
            yield char, True
        elif char == "#" and (at == 0 or text[at - 1] == " "):
            return
        else:
            yield char, False


def flow(text: str) -> list[str]:
    """`[uv, run, 'a, b']` as a list."""
    parts = [""]
    for char, quoted in pieces(text.strip()[1:-1]):
        if char == "," and not quoted:
            parts.append("")
        else:
            parts[-1] += char
    return [scalar(part) for part in parts if part.strip()]


def section(text: str, name: str) -> list[tuple[int, str]]:
    """The lines below a top-level key of a settings file: indentation and content, without comments."""
    out: list[tuple[int, str]] = []
    inside = False
    for raw in text.splitlines():
        line = "".join(char for char, _ in pieces(raw)).rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0 and not line.startswith("- "):
            inside = line.split(":", 1)[0] == name
            continue
        if inside:
            out.append((indent, line.strip()))
    return out


def targets_in(text: str) -> list[dict[str, Any]]:
    """The `targets` of the project's commands: the part of YAML the template uses, as Python brings no reader."""
    out: list[dict[str, Any]] = []
    item = -1  # where the dashes of the targets stand
    key = ""
    lines = section(text, "targets")
    while lines:
        indent, line = lines.pop(0)
        if line.startswith("- ") and (item < 0 or indent == item):
            item, line = indent, line[2:].strip()
            out.append({})
        elif line.startswith("- "):
            if out and isinstance(out[-1].get(key), list):
                out[-1][key].append(scalar(line[2:]))
            continue
        key, colon, value = line.partition(":")
        key, value = key.strip(), value.strip()
        if not colon or not out:
            continue
        while value.startswith("[") and not value.endswith("]") and lines:
            value += " " + lines.pop(0)[1]
        out[-1][key] = flow(value) if value.startswith("[") else scalar(value) if value else []
    return out


def git(*asked: str) -> str:
    import subprocess

    try:
        return subprocess.run(["git", *asked], capture_output=True, text=True, encoding="utf-8", check=True).stdout  # noqa: S603, S607
    except (OSError, subprocess.CalledProcessError):
        return ""


def versions(name: str) -> list[str]:
    """A file of the project, the one that counts first (rules/settings.md): the default branch's, then this folder's."""
    out = [git("show", f"{git('rev-parse', '--abbrev-ref', 'origin/HEAD').strip() or 'origin/main'}:{name}")]
    top = git("rev-parse", "--show-toplevel").strip()
    try:
        out.append((Path(top or ".") / name).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        pass
    return [text for text in out if text]


OLD_QUALITY = ".sdd/settings/quality.yaml"  # held the limits and the targets until 0.22; still read


def commands_in(text: str) -> str:
    """The commands of a tech.md: the `yaml` block whose first line is `# sdd-commands`."""
    found = re.search(r"^```ya?ml[ \t]*\n(# sdd-commands[ \t]*\n.*?)^```", text, re.MULTILINE | re.DOTALL)
    return found[1] if found else ""


def known_targets() -> list[dict[str, Any]]:
    files = [commands_in(text) for text in versions(".sdd/steering/tech.md")] + versions(OLD_QUALITY)
    return [target for text in files for target in targets_in(text)]


def coverage_threshold() -> float:
    for text in versions(".sdd/settings/settings.yaml") + versions(OLD_QUALITY):
        for _, line in section(text, "coverage"):
            if line.startswith("threshold:"):
                try:
                    return float(line.split(":", 1)[1])
                except ValueError:
                    pass
    return 90.0


def words(command: Any) -> list[str]:
    import shlex

    return shlex.split(command) if isinstance(command, str) else [str(part) for part in command or []]


def listed(argv: list[str], targets: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The target whose command `argv` is, with or without more arguments behind it."""
    for target in targets:
        for key in LISTED:
            if (command := words(target.get(key))) and argv[: len(command)] == command:
                return target
    return None


def may_run(argv: list[str], targets: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The target a command belongs to ({}: none, but it may run), or None when `run` does not run it.

    Whoever allows `sdd_agent.py run` in Claude Code allows what stands behind it too. So it runs only the
    commands the project's settings list, Lean, and the plugin's own checks.
    """
    import shlex

    if target := listed(argv, targets):
        return target
    top = Path(git("rev-parse", "--show-toplevel").strip() or ".").resolve()
    inside = lambda path: any(path.resolve().is_relative_to(one) for one in (top, (main_checkout() or top).resolve()))  # noqa: E731
    if Path(argv[0]).name != argv[0] and inside(Path(argv[0])):  # a `./lake` of the project's own
        return None
    program = Path(argv[0]).stem.lower()
    if program == "lake" and (argv[1:2] in (["build"], ["test"], ["exe"]) or argv[1:3] == ["env", "lean"]):
        return {}
    if not re.fullmatch(r"py|python[\d.]*", program) or len(argv) < 2:
        return None
    script = Path(argv[1])
    # A script of that name inside the project is the project's, not the plugin's.
    if script.name not in PLUGIN_SCRIPTS or inside(script):
        return None
    if script.name == "sdd_mutate.py":  # it runs what these say, through a shell
        for at, part in enumerate(argv):
            name, equals, given = part.partition("=")
            if len(name) > 2 and ("--tests".startswith(name) or "--load".startswith(name)):
                given = given if equals else "".join(argv[at + 1 : at + 2])
                if re.search(r"[;&|<>`$\n()]", given) or not listed(shlex.split(given), targets):
                    return None
    return {}


def fresh(target: dict[str, Any], key: str, since: float) -> Path | None:
    """A report the target names, when this run wrote it."""
    if not isinstance(name := target.get(key), str):
        return None
    root = target.get("root")
    file = Path(git("rev-parse", "--show-toplevel").strip() or ".") / (root if isinstance(root, str) else "") / name
    try:
        return file if file.stat().st_mtime >= since - 2 else None  # some file systems keep whole seconds
    except OSError:
        return None


def junit(file: Path) -> dict[str, Any]:
    """How many tests ran and failed, and the slowest ones."""
    import xml.etree.ElementTree as ElementTree

    cases = []
    failed = 0
    for case in ElementTree.parse(file).iter("testcase"):  # noqa: S314 - the project's own tests wrote it
        failed += any(child.tag in ("failure", "error") for child in case)
        name = "::".join(part for part in (case.get("classname"), case.get("name")) if part)
        cases.append((float((case.get("time") or "0").replace(",", "")), name))
    slowest = sorted(cases, reverse=True)[:5]
    return {"tests": len(cases), "failed": failed, "slow": [{"name": name[:300], "seconds": seconds} for seconds, name in slowest]}


def covered(file: Path) -> float | None:
    """The percentage of a coverage report, LCOV or Cobertura."""
    import xml.etree.ElementTree as ElementTree

    text = file.read_text(encoding="utf-8")
    if text.lstrip().startswith("<"):
        root = ElementTree.fromstring(text)  # noqa: S314 - the project's own tests wrote it
        valid, hit = root.get("lines-valid"), root.get("lines-covered")
        if valid and hit and int(valid):
            return round(100 * int(hit) / int(valid), 1)
        return round(100 * float(rate), 1) if (rate := root.get("line-rate")) else None
    count = {name: sum(int(line[3:]) for line in text.splitlines() if line.startswith(name)) for name in ("LF:", "LH:")}
    return round(100 * count["LH:"] / count["LF:"], 1) if count["LF:"] else None


def report(args: argparse.Namespace, result: dict[str, Any]) -> None:
    """Send what a command came to. The command's own result never depends on it."""
    if not AGENT:
        return
    now = saved()
    where = {
        "repo": args.repo or now.get("repo") or origin(),
        "spec": args.spec or now.get("spec"),
        "stage": args.stage or now.get("stage") or "",
    }
    if not where["repo"] or not where["spec"]:
        print("sdd: not sent to the dashboard: say the spec once with `beat --spec <spec> --stage <stage>`.", file=sys.stderr)
        return
    try:
        call("POST", "/agent/runs", where | result)
    except (SystemExit, OSError, ValueError, KeyError) as error:
        print(f"sdd: not sent to the dashboard: {error}", file=sys.stderr)


def run(args: argparse.Namespace) -> int:
    """Run a command as it is, and send how long it took, whether it passed, and its numbers. Never its output."""
    import shutil
    import signal
    import subprocess

    argv = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
    if not argv:
        sys.exit("Say the command behind `--`.")
    targets = known_targets()
    target = may_run(argv, targets)
    if target is None:
        print("sdd: not run. `run` takes only the commands the `targets` in .sdd/steering/tech.md list, Lean, and the plugin's "
              "sdd_lean.py and sdd_mutate.py. Run this one directly, or list it there first.", file=sys.stderr)  # fmt: skip
        return 125
    program = shutil.which(argv[0])  # on Windows also finds npm.cmd and the like
    if not program:
        print(f"sdd: {argv[0]}: command not found", file=sys.stderr)
        return 127

    def stop(*_: object) -> None:
        raise KeyboardInterrupt

    keep = args.kind == "mutation"  # its result is what it prints
    before = signal.signal(signal.SIGTERM, stop)
    began, clock = time.time(), time.monotonic()
    printed: list[bytes] = []
    child = subprocess.Popen([program, *argv[1:]], stdout=subprocess.PIPE if keep else None)  # noqa: S603
    try:
        for line in child.stdout or ():
            printed.append(line)
            sys.stdout.buffer.write(line)
            sys.stdout.buffer.flush()
        code = child.wait()
    except KeyboardInterrupt:  # stopped from outside, for example at a time limit: that is a result too
        child.terminate()
        code = 130
    finally:
        signal.signal(signal.SIGTERM, before)
    result: dict[str, Any] = {
        "command": args.kind,
        "name": str(target.get("name") or program_name(argv))[:80],
        "seconds": round(time.monotonic() - clock, 2),
        "ok": code == 0,
    }
    try:
        if args.kind == "test":
            result["limit"] = float(target.get("test_seconds") or TEST_SECONDS)
            if file := fresh(target, "junit", began):
                result |= junit(file)
        elif args.kind == "coverage":
            result["threshold"] = coverage_threshold()
            if file := fresh(target, "coverage_report", began):
                result["percent"] = covered(file)
        elif keep:
            found = json.loads(b"".join(printed))
            result |= {name: found[name] for name in ("breaks", "noticed") if isinstance(found.get(name), int)}
    except (OSError, ValueError, SyntaxError, AttributeError, TypeError) as error:  # a report that cannot be read
        print(f"sdd: the report of this run could not be read: {error}", file=sys.stderr)
    report(args, result)
    return code if code >= 0 else 128 - code


def program_name(argv: list[str]) -> str:
    """What to call a command no target names: `lake build`, `sdd_mutate.py`."""
    first = Path(argv[0]).stem
    return Path(argv[1]).name if first.startswith("py") else " ".join([first, *argv[1:2]])


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        # Read by a program (a conversation, a pipe): UTF-8 whatever the machine's own encoding is (Windows).
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--as", dest="named", metavar="AGENT", default=os.environ.get("SDD_AGENT"),
                        help="which agent of this folder: its id or its name (not needed while there is one only)")  # fmt: skip
    commands = parser.add_subparsers(dest="command", required=True)

    def describing(name: str, **more: Any) -> argparse.ArgumentParser:
        sub = commands.add_parser(name, **more)
        for option in ("repo", "spec", "location", "activity"):
            sub.add_argument(f"--{option}")
        sub.add_argument("--stage", metavar="STAGE", help=f"what you do for the spec: {', '.join(STAGES)}")
        sub.add_argument("--state", choices=["working", "waiting", "idle", "stopped"])
        sub.add_argument("--step", action="append", metavar="done|doing|todo:TEXT", help="repeat; replaces the plan")
        return sub

    describing("beat").add_argument("--interval", type=int, help="seconds until the next beat (default 30)")
    watching = describing("watch")
    watching.add_argument("--once", action="store_true", help="end as soon as something has arrived")
    listening = describing("listen", help="answer each message, and handle each answer, with this agent's own `claude -p` session")
    listening.add_argument("--permission-mode", default="acceptEdits", help="passed to `claude -p` (default acceptEdits)")
    listening.add_argument("--timeout", type=int, default=3600, help="seconds one call may take")
    listening.add_argument("--limit", type=int, default=20, help="calls one conversation takes per hour")
    listening.add_argument("--until-done", action="store_true", help="answer what waits now, then end")
    listening.add_argument("--codex", action="store_true", help="with Codex (`codex exec`) instead of Claude Code")
    for sub in (watching, listening):
        sub.add_argument("--every", type=int, default=30)
        sub.add_argument("--no-live", action="store_true", help="beats only, no WebSocket")
    for name, said in (("setup", "what the command from the dashboard runs: sign in, give the project the plugin, and start its agents"), ("up", "run every agent you own in the project that runs on this machine")):
        starting = commands.add_parser(name, help=said)
        starting.add_argument("--api", required=True, help="the dashboard's address for agents")
        starting.add_argument("--site", required=True, help="the dashboard's address")
        starting.add_argument("--project", required=True, help="the project's key")
        starting.add_argument("--usage-key", default="", help="as in `login`")
        if name == "setup":
            starting.add_argument("--source", required=True, help="where Claude Code gets the plugin from: a GitHub repository or a git URL")
            starting.add_argument("--agent", default="", help="only the agent with this id")
            starting.add_argument("--from-link", action="store_true", help="set by `open`: this window is not the person's own terminal")
    commands.add_parser("open", help="what a link of the dashboard's button runs").add_argument("url")
    joining = commands.add_parser("join", help="connect an agent you made on the dashboard, on your sign-in")
    joining.add_argument("--api", required=True, help="the dashboard's address for agents")
    joining.add_argument("--agent", required=True, help="the agent's id")
    signing = commands.add_parser("login", help="connect this machine to your sign-in to the dashboard, once per machine")
    signing.add_argument("--api", required=True, help="the dashboard's address for agents")
    signing.add_argument("--site", default="", help="the dashboard's address: you connect this machine there with a button")
    signing.add_argument("--usage-key", default="", help="the key the dashboard meters connections by, as the agent's card gives it; no credential")
    signing.add_argument("--sign-in", default="", help="(older dashboards) the address of the sign-in page")
    signing.add_argument("--client", default="", help="(older dashboards) the id of the sign-in's app client")
    signing.add_argument("--no-browser", action="store_true", help="print the address instead of opening a browser")
    signing.add_argument("--wait", type=int, default=300, help="seconds to wait for the sign-in")
    signing.add_argument("--again", action="store_true", help="sign in anew although this machine is signed in")
    for name, said in (("logout", "end the sign-in on this machine"), ("signed-in", "exit 0 when this machine is signed in")):
        commands.add_parser(name, help=said).add_argument("--api", required=True)
    commands.add_parser("joined", help="exit 0 when this folder holds an agent (with --as: that agent)")
    commands.add_parser("who", help="the agents this folder holds")
    commands.add_parser("say").add_argument("text")
    timing = commands.add_parser("run", help="run a command and send the dashboard how long it took; without an agent, only run it")
    timing.add_argument("--kind", required=True, choices=["lean", "test", "coverage", "mutation", "other"])
    timing.add_argument("argv", nargs=argparse.REMAINDER, metavar="-- COMMAND", help="the command, as it is")
    covering = commands.add_parser("coverage", help="send a coverage you worked out from a report `run` cannot read")
    covering.add_argument("--target", required=True, help="the target's name in .sdd/steering/tech.md")
    covering.add_argument("--percent", required=True, type=float)
    for sub in (timing, covering):
        for option in ("repo", "spec", "stage"):
            sub.add_argument(f"--{option}", help="when it is not the one of your last beat")
    done = commands.add_parser("committed")
    for option in ("repo", "spec", "subject", "at", "commit"):
        done.add_argument(f"--{option}", required=option in ("subject", "at"), default="")
    ticket = commands.add_parser("ticket")
    ticket.add_argument("ref", help="like SDD-1; with no option, prints what is new on the ticket since you last read it")
    ticket.add_argument("--all", action="store_true", help="print every comment")
    ticket.add_argument("--last", type=int, help="print the newest n comments")
    ticket.add_argument("--range", help="print the comments numbered i-j (from 1, oldest first)")
    ticket.add_argument("--note", help="replace the note you keep on the ticket for whoever goes on with the work")
    ticket.add_argument("--note-file", help="a UTF-8 file that holds the note")
    for option in ("status", "assignee", "priority", "comment", "link"):
        ticket.add_argument(f"--{option}")
    ticket.add_argument("--comment-file", help="a UTF-8 file that holds the comment: for long text, or text with quotes")
    ticket.add_argument(
        "--split-file",
        help='propose to split the ticket; a person approves, and the dashboard makes the tickets. A UTF-8 JSON file: {"reason": ..., '
        '"items": [{"summary": ..., "spec": ..., "scope": ..., "depends": ["1" (an item by its place), "SDD-6"], "ticket": "SDD-7" (only the split ticket itself, '
        "when it is a part of another one already)}]}",
    )
    commands.add_parser("tickets").add_argument("project", nargs="?")
    commands.add_parser("agents", help="the running agents of your owner in the project, to hand work to").add_argument("--role")

    args = parser.parse_args()
    if args.command == "join":
        return join(args)
    if args.command == "login":
        return login(args)
    if args.command in ("setup", "up", "open"):
        log(args.command)
        if args.command == "setup" and not args.from_link:
            keep_path()
        widen_path()
        return {"setup": setup, "up": up, "open": open_link}[args.command](args)
    if args.command == "logout":
        return logout(args)
    if args.command == "signed-in":
        sys.exit(0 if logged_in(args.api.rstrip("/")) else 1)
    if args.command == "who":
        return print(json.dumps([{k: v for k, v in agent.items() if k != "folder"} for agent in kept()], ensure_ascii=False, indent=2))
    AGENT.update(choose(args.named) or {})
    if args.command == "joined":
        sys.exit(0 if AGENT or (kept() and not args.named) else 1)
    if args.command == "run":
        sys.exit(run(args))
    if args.command == "coverage":
        return report(args, {"command": "coverage", "name": args.target, "percent": args.percent, "threshold": coverage_threshold()})
    if args.command == "listen":
        return listen(args)
    if args.command == "watch":
        return watch(args)
    if args.command == "beat":
        out = beat(args)
    elif args.command == "say":
        out = call("POST", "/agent/messages", {"text": args.text})
    elif args.command == "committed":
        fields = {"repo": args.repo or saved().get("repo"), "commit": args.commit or ""}
        out = call("POST", "/agent/answers/committed", {"spec": args.spec, "subject": args.subject, "at": args.at} | fields)
    elif args.command == "ticket":
        body: dict[str, Any] = {"ref": args.ref}
        body |= {name: value for name in ("status", "assignee", "priority", "comment") if (value := getattr(args, name))}
        if args.comment_file:
            body["comment"] = Path(args.comment_file).read_text(encoding="utf-8").strip()
        if "comment" in body:
            body["comment"] = send_pictures(body["comment"], args.ref)
        if args.link:
            repo, _, spec = args.link.rpartition(":")
            body["link"] = {"repo": repo, "spec": spec}
        if args.note_file:
            body["note"] = Path(args.note_file).read_text(encoding="utf-8").strip()
        elif args.note is not None:
            body["note"] = args.note
        if args.split_file:
            try:
                body["split"] = json.loads(Path(args.split_file).read_text(encoding="utf-8"))
            except ValueError as error:
                sys.exit(f"{args.split_file} is not JSON: {error}")
        if len(body) == 1:  # nothing to change: read it
            asked = "?all=1" if args.all else f"?last={args.last}" if args.last else ""
            if args.range:
                low, _, high = args.range.partition("-")
                asked = f"?from={low}&to={high or low}"
            page = call("GET", "/agent/tickets/" + args.ref + asked)
            ticket = page["ticket"]
            print(f"{args.ref}: {ticket['summary']} [{ticket['status']}]")
            print_tree(page)
            if asked or not page.get("earlier"):
                print(f"\n{page.get('description') or ''}")
            for note in page.get("notes", []):
                whose = "your note" if note.get("mine") else f"note by {note.get('by', '')}"
                print(f"\n--- {whose}, {note.get('at', '')}\n{note.get('text', '')}")
            shown = page.get("comments", [])
            if page.get("earlier"):
                print(f"\n({page['earlier']} earlier of {page.get('total', 0)} comments are not shown: --last <n>, --range <i>-<j>, or --all)")
            if not shown:
                print("\n(no new comments)")
            for comment in shown:
                who = "a person" if comment.get("author") == "user" else comment.get("author", "")
                print(f"\n--- comment {comment.get('n')}, by {comment.get('by', '')} ({who}) at {comment.get('at', '')}")
                if place := comment.get("place"):  # the comment is about this place of a document of the spec
                    where = " > ".join(part for part in (place.get("path"), place.get("heading")) if part)
                    quoted = f' "{place["quote"]}"' if place.get("quote") else ""
                    done = " (resolved)" if comment.get("resolved") else ""
                    print(f"[{place.get('spec', '')}/{where}]{quoted}{done}")
                print(with_pictures(comment.get("text", ""), args.ref))
            return
        else:
            out = call("POST", "/agent/tickets", body)["ticket"]
            if args.split_file and not out.get("split"):
                sys.exit("The dashboard did not take the proposal: it is older than this client.")
    elif args.command == "agents":
        found = call("GET", "/agent/agents" + (f"?role={urllib.parse.quote(args.role)}" if args.role else ""))["agents"]
        for one in found:
            print(f"@{one['name']} ({one['role']})" + (f", working: {one['activity']}" if one["state"] == "working" and one["activity"] else ""))
        return None if found else print("(none is running)")
    else:
        out = call("GET", "/agent/tickets" + (f"?project={args.project}" if args.project else ""))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
