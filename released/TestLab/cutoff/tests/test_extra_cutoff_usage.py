"""T3 extra test for cutoff's pass-through tool: wrong arguments give exit 2 and a usage line on stderr."""
import passthrough


def test_extra_passthrough_wrong_arguments_usage_on_stderr(capsys):
    assert passthrough.main([]) == 2
    assert capsys.readouterr().err.startswith("usage:")
