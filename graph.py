import matplotlib.pyplot as plt

epochs = list(range(1, 31))

train_acc = [
    0.2871, 0.4236, 0.4828, 0.5092, 0.5278, 0.5381, 0.5488, 0.5562, 0.5630, 0.5665,
    0.5677, 0.5765, 0.5791, 0.5814, 0.5902, 0.5886, 0.5927, 0.5956, 0.5967, 0.5975,
    0.5996, 0.6052, 0.6088, 0.6066, 0.6128, 0.6104, 0.6146, 0.6173, 0.6197, 0.6174
]

val_acc = [
    0.3821, 0.4726, 0.5138, 0.5318, 0.5311, 0.5497, 0.5437, 0.5559, 0.5630, 0.5669,
    0.5690, 0.5658, 0.5639, 0.5772, 0.5847, 0.5791, 0.5853, 0.5759, 0.5878, 0.5844,
    0.5883, 0.5931, 0.5840, 0.5899, 0.5925, 0.5946, 0.5869, 0.5956, 0.5867, 0.5986
]

train_loss = [
    1.7439, 1.4868, 1.3410, 1.2812, 1.2395, 1.2111, 1.1839, 1.1694, 1.1561, 1.1380,
    1.1263, 1.1167, 1.1094, 1.0997, 1.0879, 1.0810, 1.0763, 1.0686, 1.0639, 1.0603,
    1.0525, 1.0420, 1.0378, 1.0381, 1.0247, 1.0219, 1.0158, 1.0128, 1.0082, 1.0087
]

val_loss = [
    1.5718, 1.3654, 1.2797, 1.2211, 1.2161, 1.1823, 1.1773, 1.1541, 1.1452, 1.1308,
    1.1233, 1.1507, 1.1429, 1.1072, 1.0983, 1.1015, 1.0993, 1.0988, 1.0819, 1.0846,
    1.0926, 1.0808, 1.1050, 1.0812, 1.0788, 1.0696, 1.0870, 1.0670, 1.0903, 1.0745
]
plt.figure(figsize=(14, 5))

plt.subplot(1, 2, 1)
plt.plot(epochs, train_acc, 'b-o', label='Train Accuracy')
plt.plot(epochs, val_acc, 'r-o', label='Validation Accuracy')
plt.title('Accuracy over Epochs')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.legend()
plt.grid(True)

plt.subplot(1, 2, 2)
plt.plot(epochs, train_loss, 'b-o', label='Train Loss')
plt.plot(epochs, val_loss, 'r-o', label='Validation Loss')
plt.title('Loss over Epochs')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()