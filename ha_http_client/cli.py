"""CLI for Home Assistant operations. Used by the Claude Code skill."""

import argparse
import json
import os
import sys

from ha_http_client import SimpleHTTPHomeAssistantClient


def get_client() -> SimpleHTTPHomeAssistantClient:
    url = os.environ.get("HA_URL")
    token = os.environ.get("HA_TOKEN")
    if not url:
        print("Error: HA_URL environment variable is not set", file=sys.stderr)
        raise SystemExit(1)
    if not token:
        print("Error: HA_TOKEN environment variable is not set", file=sys.stderr)
        raise SystemExit(1)
    return SimpleHTTPHomeAssistantClient(url=url, token=token)


def cmd_states(args):
    client = get_client()
    states = client.get_states()
    # Summarise by default; --full for raw dump
    if args.full:
        print(json.dumps(states, indent=2))
    else:
        summary = [
            {"entity_id": s["entity_id"], "state": s["state"], "name": s.get("attributes", {}).get("friendly_name")}
            for s in states
        ]
        print(json.dumps(summary, indent=2))


def cmd_state(args):
    client = get_client()
    state = client.get_state(args.entity_id)
    print(json.dumps(state, indent=2))


def cmd_turn_on(args):
    client = get_client()
    result = client.turn_on(args.entity_id)
    print(json.dumps({"success": True, "action": "turn_on", "entity_id": args.entity_id, "result": result}))


def cmd_turn_off(args):
    client = get_client()
    result = client.turn_off(args.entity_id)
    print(json.dumps({"success": True, "action": "turn_off", "entity_id": args.entity_id, "result": result}))


def cmd_brightness(args):
    client = get_client()
    level = max(0, min(100, args.level))
    client.set_brightness(args.entity_id, level)
    print(json.dumps({"success": True, "entity_id": args.entity_id, "brightness_pct": level}))


def cmd_color(args):
    client = get_client()
    client.set_color(args.entity_id, args.color)
    print(json.dumps({"success": True, "entity_id": args.entity_id, "color": args.color}))


def cmd_service(args):
    client = get_client()
    payload = json.loads(args.data) if args.data else {}
    if args.entity_id:
        payload.setdefault("entity_id", args.entity_id)
    result = client._post(f"/services/{args.domain}/{args.service}", payload)
    print(json.dumps({"success": True, "domain": args.domain, "service": args.service,
                      "entity_id": args.entity_id, "result": result}))


def cmd_assist(args):
    client = get_client()
    result = client.send_assist_command(args.text)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(prog="ha-client", description="Home Assistant CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_states = sub.add_parser("states", help="List all entity states")
    p_states.add_argument("--full", action="store_true", help="Include full attributes")

    p_state = sub.add_parser("state", help="Get state of a single entity")
    p_state.add_argument("entity_id", help="Entity ID (e.g. light.living_room)")

    p_on = sub.add_parser("turn-on", help="Turn on a device")
    p_on.add_argument("entity_id", help="Entity ID")

    p_off = sub.add_parser("turn-off", help="Turn off a device")
    p_off.add_argument("entity_id", help="Entity ID")

    p_brightness = sub.add_parser("brightness", help="Set light brightness (0-100)")
    p_brightness.add_argument("entity_id", help="Entity ID")
    p_brightness.add_argument("level", type=int, help="Brightness 0-100")

    p_color = sub.add_parser("color", help="Set light color by name")
    p_color.add_argument("entity_id", help="Entity ID")
    p_color.add_argument("color", help='Color name (e.g. "red", "warm white")')

    p_service = sub.add_parser("service", help="Call any HA service")
    p_service.add_argument("domain", help="Service domain (e.g. light, switch, climate)")
    p_service.add_argument("service", help="Service name (e.g. turn_on, set_temperature)")
    p_service.add_argument("entity_id", nargs="?", default=None, help="Entity ID (optional if --data covers it)")
    p_service.add_argument("--data", help="Full service data as a JSON string", default=None)

    p_assist = sub.add_parser("assist", help="Send a natural language command via HA Assist")
    p_assist.add_argument("text", help="Natural language command")

    args = parser.parse_args()

    commands = {
        "states": cmd_states,
        "state": cmd_state,
        "turn-on": cmd_turn_on,
        "turn-off": cmd_turn_off,
        "brightness": cmd_brightness,
        "color": cmd_color,
        "service": cmd_service,
        "assist": cmd_assist,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
