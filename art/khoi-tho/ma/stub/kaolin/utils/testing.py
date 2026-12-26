"""FlexiCubes chỉ mượn hàm kiểm kích thước tensor của kaolin; thay bằng 5 dòng để khỏi cài cả kaolin."""
def check_tensor(tensor, shape=None, throw=True):
    ok = tensor.dim() == len(shape) and all(s is None or d == s for d, s in zip(tensor.shape, shape))
    if not ok and throw: raise ValueError(f"tensor {tuple(tensor.shape)} != {shape}")
    return ok
