import torch
import os 
import splitfolders 

input_folder = r"Python Practice\Datasets\PublicIssues"
output_folder = r"Python Practice\Datasets\PublicIssues_Split"

# Split into train/val/test with 80/5/15
splitfolders.ratio(
    input_folder,
    output=output_folder,
    seed=42,
    ratio=(.8, .05, .15),
    group_prefix=None
)