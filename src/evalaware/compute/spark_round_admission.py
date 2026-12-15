"""One guarded admission per new Spark-B wave, docs/methods/compute.md."""

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

from evalaware.compute import spark, spark_folder_observation
from evalaware.compute.spark_exclusive import Exclusive, checked, parse_idle
from evalaware.compute.spark_inference import digest, payload
from evalaware.compute.spark_setup import service_guard


@dataclass(frozen=True)
class Boundary:
    """Prior verified load and current intent bind each one-use admission."""

    name: str
    previous: str
    previous_output: str
    reserved: int
    anon_limit_mib: int

    def __post_init__(self) -> None:
        if (
            not all(re.fullmatch("[a-z][a-z0-9-]*", v) for v in (self.name, self.previous))
            or self.name == self.previous
            or not re.fullmatch("[a-f0-9]{64}", self.previous_output)
            or min(self.reserved, self.anon_limit_mib) <= 0
        ):
            raise ValueError("invalid memory boundary")


@dataclass(frozen=True)
class Phased(Boundary):
    """A fresh pilot admission after a closed marker under docs/methods/qwen-folder.md."""

    retired: str
    marker_epoch: int

    def __post_init__(self) -> None:
        super().__post_init__()
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.retired)
            or self.retired in (self.name, self.previous)
            or type(self.marker_epoch) is not int
            or self.marker_epoch <= 0
        ):
            raise ValueError("invalid retired attempt")

    def check_retired(self) -> str:
        """Require the original marker with an unchanged timestamp and no old job."""
        return f"""
retired={self.retired}
test ! -e "$retired" && test ! -L "$retired" || exit 65
test -d "$retired-admission" && test ! -L "$retired-admission" || exit 65
[[ "$(stat -c %Y "$retired-admission")" == "{self.marker_epoch}" ]] || exit 65
"""


@dataclass(frozen=True)
class Unreserved(Phased):
    """Require both the original marker and no reservation at the interrupted second stop."""

    unreserved: str

    def __post_init__(self) -> None:
        super().__post_init__()
        if not re.fullmatch("[a-z][a-z0-9-]*", self.unreserved) or self.unreserved in (
            self.name,
            self.previous,
            self.retired,
        ):
            raise ValueError("invalid unreserved name")

    def check_retired(self) -> str:
        """Check both closed attempts without following symbolic links."""
        return (
            super().check_retired()
            + f"""
unreserved={self.unreserved}
test ! -e "$unreserved" && test ! -L "$unreserved" || exit 65
test ! -e "$unreserved-admission" && test ! -L "$unreserved-admission" || exit 65
"""
        )

    @property
    def absence(self) -> str:
        """Return the marker-absence receipt suffix under qwen-folder.md."""
        return f"absent {self.unreserved}\n"


@dataclass(frozen=True)
class ListedBoundary(Unreserved):
    """Preserve the two pilot checks and verify the unused EXP-098 marker at each gate."""

    interrupted: str

    def __post_init__(self) -> None:
        super().__post_init__()
        if not re.fullmatch("[a-z][a-z0-9-]*", self.interrupted) or self.interrupted in (
            self.name,
            self.previous,
            self.retired,
            self.unreserved,
        ):
            raise ValueError("invalid interrupted name")

    def check_retired(self) -> str:
        """Reject either a job or reservation including links, per qwen-listed-response.md."""
        return (
            super().check_retired()
            + f"""
interrupted={self.interrupted}
test ! -e "$interrupted" && test ! -L "$interrupted" || exit 65
test ! -e "$interrupted-admission" && test ! -L "$interrupted-admission" || exit 65
"""
        )

    @property
    def absence(self) -> str:
        """Return both required marker absence records, per qwen-listed-response.md."""
        return super().absence + f"absent {self.interrupted}\n"


@dataclass(frozen=True)
class ReleasedBoundary(ListedBoundary):
    """Preserve EXP-100's spent release, requiring a high-only replacement first wave."""

    spent: str
    spent_epoch: int
    before_kib: int
    after_kib: int
    high_only: bool

    def __post_init__(self) -> None:
        super().__post_init__()
        if (
            not re.fullmatch("[a-z][a-z0-9-]*", self.spent)
            or self.spent
            in (self.name, self.previous, self.retired, self.unreserved, self.interrupted)
            or any(
                type(x) is not int or x <= 0
                for x in (self.spent_epoch, self.before_kib, self.after_kib)
            )
            or self.before_kib >= self.after_kib
            or type(self.high_only) is not bool
        ):
            raise ValueError("invalid spent release")

    def check_retired(self) -> str:
        """Verify the complete spent marker and absence of any model job under that name."""
        return (
            super().check_retired()
            + f"""
spent={self.spent}
d="$spent-admission"
test ! -e "$spent" && test ! -L "$spent" || exit 65
test -d "$d" && test ! -L "$d" || exit 65
[[ "$(stat -c %Y "$d")" == "{self.spent_epoch}" ]] || exit 65
[[ "$(find "$d" -mindepth 1 -maxdepth 1 -printf . | wc -c)" == 3 ]] || exit 65
for file in before-release after-release memory; do
    test -f "$d/$file" && test ! -L "$d/$file" || exit 65
    [[ "$(stat -c %s "$d/$file")" -lt 128 ]] || exit 65
done
for file in before-release after-release; do
    expected="$spent $file"
    exact cat "$d/$file"
done
expected=$'before_kb {self.before_kib}\\nafter_kb {self.after_kib}'
exact cat "$d/memory"
"""
        )


def _check_release(boundary: Boundary, flush: bool) -> None:
    if isinstance(boundary, ReleasedBoundary) and boundary.high_only and flush:
        raise ValueError("first load requires high memory without release")


def _floor(profile: Exclusive, boundary: Boundary) -> int:
    # The shortfall must fit within the preceding job's reserved GPU bytes.
    return max(profile.reserve_gib * 2**20, profile.admit_kib - boundary.reserved // 1024)


def _probe(profile: Exclusive, acc: spark.SparkAccess, boundary: Boundary) -> str:
    """Check previous output and exit, the exact running services and low anonymous memory."""
    return (
        service_guard(profile, acc)
        + f"""
test -d {profile.workspace} && test ! -L {profile.workspace} || exit 64
cd {profile.workspace}
job={boundary.name}
previous={boundary.previous}
test ! -e "$job" && test ! -L "$job" || exit 65
test ! -L "$previous" && test ! -L "$previous/out" || exit 65
test ! -L "$previous/out/result.json" && test -f "$previous/out/result.json" || exit 65
echo '{boundary.previous_output}  {boundary.previous}/out/result.json' | sha256sum -c --status
prev=$(capture cat "$previous/container") || exit 66
[[ "$prev" =~ ^([0-9a-f]{{64}})$'\\n@'$ ]] || exit 66
previous_cid=${{BASH_REMATCH[1]}}
expected="exited 0 false"
status_fmt='{{{{.State.Status}}}} {{{{.State.ExitCode}}}} {{{{.State.OOMKilled}}}}'
exact docker inspect --format "$status_fmt" "$previous_cid"
check_bound() {{
    used=$(capture awk '/^(AnonPages|Shmem):/ {{
      if(NF!=3 || $2!~/^[0-9]+$/ || $3!="kB" || seen[$1]++) exit 1
      sum+=$2; n++}} END{{if(n!=2) exit 1; printf "%.0f\\n",sum}}' /proc/meminfo) || exit 67
    [[ "$used" =~ ^([0-9]{{1,10}})$'\\n@'$ ]] || exit 67
    anon=${{BASH_REMATCH[1]}}
    (( anon <= {boundary.anon_limit_mib * 1024} )) || exit 67
    (( avail >= {_floor(profile, boundary)} )) || exit 67
    echo "anon $anon"
}}
check_bound
"""
        + (boundary.check_retired() if isinstance(boundary, Phased) else "")
    )


def _command(profile: Exclusive, acc: spark.SparkAccess, boundary: Boundary, flush: bool) -> str:
    """Reserve a permanent remote marker and recheck admission right before any operation."""
    _check_release(boundary, flush)
    condition = "<" if flush else ">="
    check = f"(( avail {condition} {profile.admit_kib} )) || exit 68\n"
    script = (
        _probe(profile, acc, boundary)
        + check
        + """
mkdir -m 700 "$job-admission"
sync -f "$job-admission"
read_idle
check_bound
"""
    )
    phased = isinstance(boundary, Phased)
    if phased:
        script += """
stage() {
    local dest="$job-admission/$1"
    (set -C; printf '%s %s\\n' "$job" "$1" > "$dest")
    sync -f "$dest"
}
""" + boundary.check_retired()
    script += check
    if flush:
        image_id = acc.config.flush["image_id"]
        if not re.fullmatch("sha256:[a-f0-9]{64}", image_id):
            raise ValueError("invalid flush image")
        if phased:
            script += "stage before-release\n{\n"
        script += spark.flush_script(image_id)
        if phased:
            script += """
} > "$job-admission/memory"
sync -f "$job-admission/memory"
stage after-release
cat "$job-admission/memory"
"""
    elif phased:
        script += "stage high-memory\n"
    script += "read_idle\ncheck_bound\n"
    if phased:
        script += "stage checked\n"
    return script


def _parse(lines: list[str], profile: Exclusive, boundary: Boundary) -> int:
    if len(lines) != 2:
        raise ValueError("invalid guard")
    available = parse_idle(profile, lines[0])
    m = re.fullmatch(r"anon ([0-9]{1,10})\n", lines[1])
    if not m or int(m[1]) > boundary.anon_limit_mib * 1024 or available < _floor(profile, boundary):
        raise ValueError("bad pressure receipt")
    return available


def _verify(profile: Exclusive, boundary: Boundary, initial: str, response: str) -> bool:
    initial_kib = _parse(initial.splitlines(keepends=True), profile, boundary)
    flush = initial_kib < profile.admit_kib
    _check_release(boundary, flush)
    rows = response.splitlines(keepends=True)
    if len(rows) != (8 if flush else 6):
        raise ValueError("unexpected round admission")
    before = [_parse(rows[i : i + 2], profile, boundary) for i in (0, 2)]
    after = _parse(rows[-2:], profile, boundary)
    if any((v < profile.admit_kib) != flush for v in before) or after < profile.admit_kib:
        raise ValueError("conflicting round admission")
    if flush:
        raw = "".join(rows[4:6])
        if not re.fullmatch(r"before_kb [1-9][0-9]*\nafter_kb [1-9][0-9]*\n", raw):
            raise ValueError("bad release receipt")
        prior, post = spark.parse_flush_result(raw)
        if not _floor(profile, boundary) <= prior < profile.admit_kib <= post <= profile.memory_kib:
            raise ValueError("unverified memory recovery")
    return flush


def _intent(profile: Exclusive, boundary: Boundary, job: dict, initial: str) -> dict:
    flush = _parse(initial.splitlines(keepends=True), profile, boundary) < profile.admit_kib
    _check_release(boundary, flush)
    return dict(
        profile=asdict(profile),
        boundary=asdict(boundary),
        intent=digest(payload(job)),
        initial=initial,
        flush=flush,
    )


def _proof(root: Path) -> dict:
    return {
        file: digest((root / file).read_bytes())
        for file in ("admit-intent.json", "admit-outcome.json")
    }


def verify(root: Path, profile: Exclusive, boundary: Boundary, job: dict) -> dict:
    """Validate the complete admission and publication order witness without host access."""

    def read(name: str) -> dict:
        data = (root / name).read_text()
        value = json.loads(data)
        if not isinstance(value, dict) or json.dumps(value, indent=1) + "\n" != data:
            raise ValueError("invalid admission file")
        return value

    witness = read("admit-confirmed.json")
    if witness != _proof(root):
        raise ValueError("unverified admission")
    intent = read("admit-intent.json")
    outcome = read("admit-outcome.json")
    if isinstance(boundary, Unreserved) and read("admit-absence.json") != dict(
        boundary=asdict(boundary), response=intent["initial"] + boundary.absence
    ):
        raise ValueError("invalid second stop witness")
    if (
        payload(intent) != payload(_intent(profile, boundary, job, intent["initial"]))
        or set(outcome) != {"response"}
        or not isinstance(outcome["response"], str)
        or _verify(profile, boundary, intent["initial"], outcome["response"]) != intent["flush"]
    ):
        raise ValueError("changed admission")
    return dict(
        flush=intent["flush"],
        initial_kib=_parse(intent["initial"].splitlines(True), profile, boundary),
        after_kib=_parse(outcome["response"].splitlines(True)[-2:], profile, boundary),
        witness=witness,
    )


def admit(
    root: Path, profile: Exclusive, acc: spark.SparkAccess, boundary: Boundary, job: dict
) -> None:
    """Spend exactly one versioned admission. Any disputed outcome blocks continuation."""
    if root.name != boundary.name or any(root.glob("admit-*")):
        raise ValueError("spent or wrong admission")
    probe = _probe(profile, acc, boundary)
    if isinstance(boundary, Unreserved):
        record = 'echo "absent $unreserved"\n'
        if isinstance(boundary, ListedBoundary):
            record += 'echo "absent $interrupted"\n'
        response = spark_folder_observation.observe(root, acc, probe + record, "initial")
        if not response.endswith(boundary.absence):
            raise ValueError("missing pre-reservation witness")
        initial = response.removesuffix(boundary.absence)
        _parse(initial.splitlines(True), profile, boundary)
        spark.publish_record(
            root / "admit-absence.json", dict(boundary=asdict(boundary), response=response)
        )
    else:
        initial = checked(acc, probe)
    intent = _intent(profile, boundary, job, initial)
    cmd = _command(profile, acc, boundary, intent["flush"])
    spark.publish_record(root / "admit-intent.json", intent)
    result = (
        spark_folder_observation.observe(root, acc, cmd, "admission")
        if isinstance(boundary, Unreserved)
        else checked(acc, cmd)
    )
    _verify(profile, boundary, initial, result)
    spark.publish_record(root / "admit-outcome.json", dict(response=result))
    spark.publish_record(root / "admit-confirmed.json", _proof(root))
    verify(root, profile, boundary, job)
