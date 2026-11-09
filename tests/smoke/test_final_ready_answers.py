"""Pre-registration revision 13: before the feedback window closes only answer stages run, and only those
whose reads are complete; grades, audits and the rest are never offered."""

from types import SimpleNamespace as NS

from experiments.final import ready_answers as RA


def stage(key, needs=(), done=False):
    return NS(key=key, needs=tuple(needs), complete=lambda ctx, d=done: d)


def test_only_answer_stages_with_complete_reads_and_not_yet_done():
    stages = [stage("local-read-B", done=True), stage("local-read-S2", done=False),
              stage("cloud-answers-B", ["local-read-B"]),
              stage("cloud-answers-S2", ["local-read-S2"]),                      # read not finished
              stage("cloud-answers-A", ["local-read-B"], done=True),             # already answered
              stage("grade-B", ["cloud-answers-B"]), stage("audit-B", ["local-read-B"])]
    assert RA.ready(None, stages) == ["cloud-answers-B"]
