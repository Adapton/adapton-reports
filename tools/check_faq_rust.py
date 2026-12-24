"""Compile the FAQ example as displayed, then exercise the history snippet."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


class Blocks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.section = None
        self.examples = {}
        self.block = None

    def handle_starttag(self, tag, attrs):
        if tag in ('section', 'h3'):
            self.section = dict(attrs).get('id')
        if tag == 'pre':
            self.block = []

    def handle_data(self, data):
        if self.block is not None:
            self.block.append(data)

    def handle_endtag(self, tag):
        if tag == 'pre':
            self.examples.setdefault(self.section, []).append(''.join(self.block))
            self.block = None


def check():
    parser = Blocks()
    parser.feed((Path(__file__).resolve().parents[1] / 'reports/faq/index.html').read_text())
    parser.close()
    setup, program = parser.examples['rust']
    history, = parser.examples['debugging']
    # Never pass the shell block to a shell. Only the revision is variable.
    repo = 'https://github.com/Adapton/adapton-rs.git'
    prefix = f'cargo new parity-demo\ncd parity-demo\ncargo add adapton-rs --git {repo} --rev '
    match = re.fullmatch(re.escape(prefix) + '([0-9a-f]{40})', setup)
    if not match:
        raise ValueError('Check the three Rust setup lines and the full commit pin')
    with TemporaryDirectory() as tmp:
        subprocess.run(['cargo', 'new', 'parity-demo'], cwd=tmp, check=True)
        project = Path(tmp) / 'parity-demo'
        subprocess.run(['cargo', 'add', 'adapton-rs', '--git', repo, '--rev', match[1]],
                       cwd=project, check=True)

        def run(source):
            (project / 'src/main.rs').write_text(source)
            return subprocess.check_output(['cargo', 'run'], cwd=project, text=True)

        expected = '40\n40\n41\n'
        result = run(program)
        if result != expected:
            raise ValueError(f'Unexpected FAQ output {result!r}')
        print('Exact example passed', result.splitlines(), flush=True)

        demand = 'println!("{}", force(&total));'
        instrumented = program.replace('fn main() {', 'fn main() {\n    set_mode(Mode::History);')
        output = run(instrumented.replace(demand, demand + '\n' + history))
        decoder = json.JSONDecoder()
        for i, value in enumerate(expected.splitlines(), 1):
            line, _, output = output.partition('\n')
            if line != value:
                raise ValueError('Wrong result in history mode')
            data, end = decoder.raw_decode(output)
            if len(data['checkpoints']) != i:
                raise ValueError('Expected one checkpoint per demand')
            output = output[end:].lstrip()
        if output:
            raise ValueError('Unexpected output after last checkpoint')
        print('History example passed with three JSON exports')


if __name__ == '__main__':
    check()
