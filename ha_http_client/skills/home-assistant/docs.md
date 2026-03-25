# ha-client CLI Reference

All commands output JSON.

## Commands

```
ha-client states                               # List all entities (entity_id, state, name)
ha-client states --full                        # List all entities with full attributes
ha-client state <entity_id>                    # Get full state of a single entity
ha-client turn-on <entity_id>                  # Turn on a device
ha-client turn-off <entity_id>                 # Turn off a device
ha-client brightness <entity_id> <0-100>       # Set light brightness (percentage)
ha-client color <entity_id> "<color>"          # Set light color by name (e.g. "red", "warm white")
ha-client service <domain> <service> [entity_id] [--data '{"key": "value"}']
                                               # Call any HA service; entity_id optional if --data covers it
ha-client assist "<text>"                      # Send natural language command via HA Assist
```

## Workflow

1. Run `ha-client states` to discover available entities and find the correct `entity_id`.
2. For on/off: use `turn-on` or `turn-off` with the entity_id.
3. For lights: use `brightness` or `color` with a light entity.
4. For thermostats, covers, or other devices: use `service` with the appropriate domain and service name.
5. For services that use non-standard payload keys (e.g. `tts_speak` uses `media_player_entity_id` instead of `entity_id`), omit the positional entity_id and pass everything via `--data`.
6. For ambiguous or complex requests: use `assist` to let HA's NLP handle it.

## TTS / Announcements

Use the `tts.speak` service. `entity_id` is the TTS engine, `media_player_entity_id` is the target speaker:

```
ha-client service tts speak --data '{"entity_id": "tts.home_assistant_cloud", "media_player_entity_id": "media_player.googlehome7350", "message": "Hello"}'
```

## Entity ID Format

Entity IDs follow the pattern `<domain>.<name>`, e.g.:
- `light.living_room`
- `switch.bedroom_fan`
- `sensor.outdoor_temperature`
- `climate.thermostat`
- `cover.garage_door`

## Response Style

One sentence confirming the action. Examples:
- "Turned on the living room lights."
- "Set bedroom brightness to 40%."
- "The outdoor temperature is 72°F."
- "Couldn't find an entity named 'garage light' — did you mean `light.garage`?"
