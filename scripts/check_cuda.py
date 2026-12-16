"""Opt-in hardware smoke test. No weights or network access needed."""

import torch
import torchvision


def main() -> None:
    print(f"torch={torch.__version__} torchvision={torchvision.__version__}")
    print(f"CUDA runtime={torch.version.cuda}")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable in this interpreter")
    print(torch.cuda.get_device_name(0))
    matrix = torch.tensor([[1., 2.], [3., 4.]], device="cuda:0")
    result = matrix @ matrix.T
    torch.cuda.synchronize()
    torch.testing.assert_close(result.cpu(), torch.tensor([[5., 11.], [11., 25.]]))
    print(f"{result.device} matrix product={result.tolist()}")
    boxes = torch.tensor([[0., 0., 4., 4.], [0., 0., 4., 4.]], device="cuda")
    scores = torch.tensor([0.9, 0.7], device="cuda")
    kept = torchvision.ops.nms(boxes, scores, 0.5)
    if not kept.is_cuda or kept.tolist() != [0]:
        raise RuntimeError("Unexpected CUDA NMS result")
    print("torchvision CUDA NMS passed")


if __name__ == "__main__":
    main()
