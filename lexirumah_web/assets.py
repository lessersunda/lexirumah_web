from pathlib import Path

from clld.web.assets import environment

import lexirumah_web

environment.append_path(
    Path(lexirumah_web.__file__).parent.joinpath("static").as_posix(),
    url="/lexirumah_web:static/",
)
environment.load_path = list(reversed(environment.load_path))
