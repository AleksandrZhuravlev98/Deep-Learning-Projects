import torch
from torchvision.datasets import ImageFolder
from torchvision import transforms 
from torch.utils.data import Dataset, DataLoader
import matplotlib.pyplot as plt 
import torch.nn as nn 
import torch.optim as optim 
from torch.utils.data import Subset
import random 
import numpy as np 
from torchmetrics import Recall

seed = 1234
# Python random
random.seed(seed)
# NumPy
np.random.seed(seed)
# PyTorch (CPU)
torch.cuda.manual_seed(seed)
torch.cuda.manual_seed_all(seed)  # if multiple GPUs

def show_BW_image():
    image, label = next(iter(dataloader_train))
    print(image.shape)
    image = image.squeeze(0).squeeze(0) 
    plt.imshow(image, cmap="gray")
    plt.show()



#=======================================
# Define convolutional NN
#=======================================

class Issues_Net(nn.Module):
    def __init__(self, num_classes):
        super().__init__()
        self.feature_extractor = nn.Sequential(
            nn.Conv2d(1,  # num of channels 
                      32, # num of convolutional filters out 
                      kernel_size=3, # size of the filter: 3 by 3 
                      padding=1),
            nn.ELU(),
            nn.MaxPool2d(kernel_size=2),
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ELU(), 
            nn.MaxPool2d(kernel_size=2),
            nn.Flatten()
            )
        self.classifier = nn.Linear(64*32*32, num_classes)
        
    def forward(self, x):
        x = self.feature_extractor(x)
        x = self.classifier(x)
        return x

#===========================
# Initialise         
#===========================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

train_transforms = transforms.Compose([
    transforms.Resize((128, 128)),
    transforms.Grayscale(),
    transforms.ToTensor()
    ])


dataset_train = ImageFolder(r"C:\Users\Zenbook\Python Practice\Datasets\PublicIssues_Split\train", 
                            transform = train_transforms)

max_samples = 3000  # number of images per epoch
indices = torch.randperm(len(dataset_train))[:max_samples]
subset_train = Subset(dataset_train, indices)


dataloader_train = DataLoader(subset_train, 
                             shuffle=True,
                             batch_size=8)




dataset_test = ImageFolder(r"C:\Users\Zenbook\Python Practice\Datasets\PublicIssues_Split\test", 
                            transform = train_transforms)

indices = torch.randperm(len(dataset_test))[:max_samples]
subset_test = Subset(dataset_test, indices)

dataloader_test = DataLoader(subset_test, 
                             shuffle=True,
                             batch_size=8)


n_epochs = 30
n_classes = 9

net = Issues_Net(num_classes = 9)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(net.parameters(), lr=0.001)


loss_history = [] 
for epoch in range(n_epochs):
    epoch_losses = []
    for images, labels in dataloader_train:
        optimizer.zero_grad() 
        outputs = net(images)
        loss = criterion(outputs, labels)
        epoch_losses.append(loss.item())
        
        loss.backward()
        optimizer.step()
    
    mean_loss = sum(epoch_losses) / len(epoch_losses)
    loss_history.append(mean_loss)
    print(f"Done with epoch {epoch +1}/{n_epochs}. Loss: {mean_loss}")


plt.plot(loss_history)


#===========================
# Evaluate
#===========================


recall_macro = Recall(task="multiclass", num_classes=9, average=None)
labels_mapping = dataset_test.class_to_idx


net.eval()

with torch.no_grad():
    for images, labels in dataloader_test:        
        outputs = net(images)       
        _, preds = torch.max(outputs, 1)        
        recall_macro(preds, labels)

recall = recall_macro.compute()        

{k: recall[v].item() for k, v in labels_mapping.items()}