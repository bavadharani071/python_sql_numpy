import numpy as np

def number_plots(rows, cols):
    total = rows * cols
    nums = np.arange(1, total + 1)
    return nums.reshape(rows, cols)

def corner_block(grid, k):
    return grid[-k:, -k:]

def to_weeks(daily):
    weeks = len(daily) // 7
    full = daily[:weeks * 7]
    return full.reshape(weeks, 7)

def repair(readings):
    result = readings.astype(float)
    mask = result < 0
    if np.any(~mask):
        avg = result[~mask].mean()
        result[mask] = avg
    return result

def dry_fields(moisture, limit=30):
    avg = moisture.mean(axis=1)
    return np.where(avg < limit)[0]

def irrigation_days(moisture, limit=30):
    dry = moisture < limit
    return dry.sum(axis=1)

def broadcast_shape(a, b):
    n = max(len(a), len(b))
    a = (1,) * (n - len(a)) + a
    b = (1,) * (n - len(b)) + b
    result = []
    for i in range(n):
        if a[i] == b[i] or b[i] == 1:
            result.append(a[i])
        elif a[i] == 1:
            result.append(b[i])
        else:
            return None
    return tuple(result)

def calibrate(readings, error):
    error = error.reshape(-1, 1)
    return readings - error

def standardise(X):
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std[std == 0] = 1
    return (X - mean) / std

def to_gray(img):
    weights = np.array([0.299, 0.587, 0.114])
    gray = (img * weights).sum(axis=2)
    return np.round(gray).astype(np.uint8)

def brighten(img, amount):
    new_img = img.astype(int) + amount
    new_img = np.clip(new_img, 0, 255)
    return new_img.astype(np.uint8)

def centre_mirror(img, size):
    top = (img.shape[0] - size) // 2
    left = (img.shape[1] - size) // 2
    crop = img[top:top + size, left:left + size]
    return crop[:, ::-1]

def fast_distances(plants, pump):
    diff = plants - pump
    total = (diff ** 2).sum(axis=1)
    return np.sqrt(total)

def brighten_left_half(img, amount):
    out = img.copy()
    middle = img.shape[1] // 2
    left = out[:, :middle].astype(int) + amount
    out[:, :middle] = np.clip(left, 0, 255)
    return out


print("1. Number Plots")
print(number_plots(2, 3))


print("\n2. Corner Block")
grid = np.arange(1, 17).reshape(4, 4)
print(corner_block(grid, 2))


print("\n3. To Weeks")
daily = np.arange(1, 17)
print(to_weeks(daily))


print("\n4. Repair")
readings = np.array([10, 20, -5, 30, -10])
print(repair(readings))


print("\n5. Dry Fields")
moisture = np.array([
    [20, 25, 30],
    [40, 45, 50],
    [10, 15, 20]
])
print(dry_fields(moisture))


print("\n6. Irrigation Days")
moisture = np.array([
    [20, 35, 25, 40],
    [45, 50, 60, 55],
    [10, 15, 20, 25]
])
print(irrigation_days(moisture))


print("\n7. Broadcast Shape")
print(broadcast_shape((3,), (2, 3)))


print("\n8. Calibrate")
readings = np.array([
    [20, 25, 30],
    [40, 45, 50],
    [60, 65, 70]
])
error = np.array([2, 3, 4])
print(calibrate(readings, error))


print("\n9. Standardise")
X = np.array([
    [10, 100],
    [20, 200],
    [30, 300]
])
print(standardise(X))


print("\n10. To Gray")
img = np.array([[[100, 150, 200]]])
print(to_gray(img))


print("\n11. Brighten")
img = np.array([
    [100, 200],
    [250, 50]
])
print(brighten(img, 30))


print("\n12. Centre Mirror")
img = np.arange(1, 26).reshape(5, 5)
print(centre_mirror(img, 3))


print("\n13. Fast Distances")
plants = np.array([
    [3, 4],
    [6, 8],
    [5, 12]
])
pump = np.array([0, 0])
print(fast_distances(plants, pump))


print("\n14. Brighten Left Half")
img = np.array([
    [100, 150, 200, 250],
    [50, 100, 150, 200]
])
print(brighten_left_half(img, 30))
