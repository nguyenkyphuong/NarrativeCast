import torch

from narrativecast.device import half_on_gpu, pick_device, run_info
from narrativecast.seed import seed_everything


def fake_hardware(monkeypatch, cuda: bool, mps: bool):
    monkeypatch.delenv("NARRATIVECAST_DEVICE", raising=False)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: cuda)
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: mps)


def test_device_order_is_cuda_mps_cpu(monkeypatch):
    for cuda, mps, want in [(1, 1, "cuda"), (0, 1, "mps"), (0, 0, "cpu")]:
        fake_hardware(monkeypatch, bool(cuda), bool(mps))
        assert pick_device() == want
    monkeypatch.setenv("NARRATIVECAST_DEVICE", "cpu")
    assert pick_device() == "cpu"


def test_cpu_keeps_float32():
    assert half_on_gpu(torch.nn.Linear(2, 2)).weight.dtype == torch.float32


def test_run_info_and_torch_seed():
    info = run_info(42, "cpu")
    assert info["seed"] == 42 and info["device"] == "cpu" and info["packages"]["torch"]
    seed_everything(7)
    a = torch.rand(3)
    seed_everything(7)
    assert torch.equal(a, torch.rand(3))
