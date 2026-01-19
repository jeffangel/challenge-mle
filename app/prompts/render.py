from jinja2 import Template, StrictUndefined

def render_prompt(template: str, variables: dict) -> str:
    return Template(template, undefined=StrictUndefined).render(**variables)