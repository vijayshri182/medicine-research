from novartis_bc.data.loader import load_baseline
from novartis_bc.data.schema import validate_train_test_alignment


def test_alignment_real(data_root):
    tr = load_baseline(data_root, "train")
    te = load_baseline(data_root, "test")
    validate_train_test_alignment(tr, te)  # no exception