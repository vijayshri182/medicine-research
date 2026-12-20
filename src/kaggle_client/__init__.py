"""Generic Kaggle CLI client (adapted from IndianCoupleComedy proven implementation).

This module is generic. Competition/project-specific workflows live elsewhere.
"""
from .client import (
    KaggleError,
    KaggleAuthError,
    KaggleSubmissionBlockedError,
    load_kaggle_token,
    get_token_source,
    check_kaggle_installed,
    check_kaggle_auth,
    get_kaggle_version,
    redact_credentials,
    run_kaggle_command,
    create_kernel_metadata,
    prepare_notebook,
    submit_notebook,
    check_kernel_status,
    poll_kernel_status,
    get_kernel_output,
    safe_extract_zip,
    discover_kaggle_username,
)

__all__ = [name for name in globals() if not name.startswith("_")]
