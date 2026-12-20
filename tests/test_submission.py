import math
import os
import tempfile
from novartis_bc.submission.validator import validate_submission, write_submission


def test_write_and_validate():
    ids = ["a", "b"]
    preds = [0.5, 1.2]
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "submission.csv")
        write_submission(path, ids, preds)
        res = validate_submission(path, ids)
        assert res["n_rows"] == 2
        assert res["finite"] is True


def test_invalid_nonfinite():
    ids = ["a"]
    preds = [float("nan")]
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "submission.csv")
        write_submission(path, ids, preds)
        try:
            validate_submission(path, ids)
            assert False, "expected ValueError"
        except ValueError:
            pass


def test_id_mismatch():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "submission.csv")
        with open(path, "w") as f:
            f.write("USUBJID,prediction\nx,1.0\n")
        try:
            validate_submission(path, ["y"])
            assert False, "expected ValueError"
        except ValueError:
            pass