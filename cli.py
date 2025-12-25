"""CLI entrypoint for SHA RMT"""
import asyncio
import click
import logging
from .utils import load_config, setup_logging
from .agent import Agent
from .relay import start_relay
from .onboarding import permit_zigbee_join, start_zwave_inclusion
from .health import get_entities, get_camera_status
from .audit import record


@click.group()
@click.option('--config', '-c', default='config.example.yaml', help='Path to YAML config')
@click.option('--debug', is_flag=True)
@click.pass_context
def cli(ctx, config, debug):
    setup_logging(debug)
    ctx.obj = load_config(config)


@cli.command("start-agent")
@click.argument('instance')
@click.pass_context
def start_agent(ctx, instance):
    """Start the agent for a named instance (runs in foreground)."""
    cfg = ctx.obj
    inst = next((i for i in cfg['instances'] if i['name'] == instance), None)
    if not inst:
        click.echo(f"Instance {instance} not found in config")
        raise SystemExit(1)
    relay_cfg = cfg['relay']
    url = f"wss://{relay_cfg['host']}:{relay_cfg['port']}/ws"
    a = Agent(type('X', (), inst), url, relay_cfg['token'])
    record('start_agent', actor=instance, details={'relay': url})
    click.echo(f"Starting agent for {instance} -> relay {url}")
    try:
        asyncio.run(a.connect())
    except KeyboardInterrupt:
        a.stop()


@cli.command('start-relay')
@click.option('--host', default='0.0.0.0')
@click.option('--port', default=8443)
@click.option('--token', default='REPLACE')
def cli_start_relay(host, port, token):
    """Start a minimal relay server (for testing). Run behind TLS in production."""
    record('start_relay', actor='local', details={'host': host, 'port': port})
    click.echo(f"Starting relay on {host}:{port}")
    try:
        asyncio.run(start_relay(host, port, token))
    except KeyboardInterrupt:
        click.echo('Relay stopped')


@cli.group()
def onboarding():
    """Onboarding helpers"""


@onboarding.command('permit-zigbee')
@click.argument('instance')
@click.pass_context
def cli_permit_zigbee(ctx, instance):
    cfg = ctx.obj
    inst = next((i for i in cfg['instances'] if i['name'] == instance), None)
    if not inst:
        click.echo(f"Instance {instance} not found")
        raise SystemExit(1)
    result = asyncio.run(permit_zigbee_join(type('X', (), inst)))
    record('permit_zigbee', actor=instance, details={'result': result})
    click.echo(f"Permit join requested: {result}")


@onboarding.command('start-zwave')
@click.argument('instance')
@click.pass_context
def cli_start_zwave(ctx, instance):
    cfg = ctx.obj
    inst = next((i for i in cfg['instances'] if i['name'] == instance), None)
    if not inst:
        click.echo(f"Instance {instance} not found")
        raise SystemExit(1)
    result = asyncio.run(start_zwave_inclusion(type('X', (), inst)))
    record('start_zwave', actor=instance, details={'result': result})
    click.echo(f"Start Z-Wave inclusion requested: {result}")


@cli.group()
def health_cmd():
    """Health and status reporting"""


@health_cmd.command('report')
@click.argument('instance')
@click.pass_context
def cli_health_report(ctx, instance):
    cfg = ctx.obj
    inst = next((i for i in cfg['instances'] if i['name'] == instance), None)
    if not inst:
        click.echo(f"Instance {instance} not found")
        raise SystemExit(1)
    cameras = asyncio.run(get_camera_status(type('X', (), inst)))
    record('health_report', actor=instance, details={'camera_count': len(cameras)})
    for c in cameras:
        click.echo(f"{c['entity_id']}: state={c['state']} image_ok={c['image_ok']}")


@cli.command('generate-readme')
@click.option('--output', default='README.md')
@click.pass_context
def generate_readme(ctx, output):
    from .scripts.generate_readme import render_readme
    cfg = ctx.obj
    render_readme(cfg, output)
    click.echo(f"Wrote {output}")


if __name__ == '__main__':
    cli()

