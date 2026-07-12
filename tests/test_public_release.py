from __future__ import annotations

from scripts.download_model import is_placeholder_url
from scripts.verify_public_release import is_prohibited_path, verify


def test_public_release_verifier_rejects_private_paths():
    assert is_prohibited_path("data/processed/posts_en.csv")
    assert is_prohibited_path("data/splits/train.csv")
    assert is_prohibited_path("models/sns_classifier_v1.joblib")
    assert not is_prohibited_path("data/sample/posts_en_sample.csv")
    assert not is_prohibited_path("reports/model_comparison.json")


def test_public_release_candidate_has_no_prohibited_tracked_files():
    assert verify() == []


def test_model_downloader_rejects_placeholder_urls():
    assert is_placeholder_url("")
    assert is_placeholder_url("https://example.com/model.joblib")
    assert not is_placeholder_url("https://github.com/Kube13/sns-post-classifier/releases/download/v1.0.0/sns_classifier_v1.joblib")
