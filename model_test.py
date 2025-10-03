import json
import pickle
import torch
import torch.nn as nn
import numpy as np
import random
from sklearn.preprocessing import LabelEncoder
from keras.preprocessing.sequence import pad_sequences  # or custom version

# ---- Define the same model architecture here ----
class NeuralNet(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super(NeuralNet, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, num_classes)

    def forward(self, x):
        out = self.fc1(x)
        out = self.relu(out)
        out = self.fc2(out)
        return out
# ------------------------------------------------

# Load intents
with open("intents.json") as file:
    data = json.load(file)

# load tokenizer
with open("tokenizer.pkl", "rb") as f:
    tokenizer = pickle.load(f)

# load label encoder
with open("label_encoders.pkl", "rb") as encoder_file:
    label_encoder = pickle.load(encoder_file)

input_size = 20        # or the vocab size you used
hidden_size = 128      # must match training
output_size = len(label_encoder.classes_)

model = NeuralNet(input_size, hidden_size, output_size)
model.load_state_dict(torch.load("chat_model.pt"))
model.eval()
