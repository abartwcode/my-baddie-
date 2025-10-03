import json
import pickle
import re
import numpy as np
from collections import defaultdict
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from sklearn.preprocessing import LabelEncoder

# 📥 Load intents file
with open("intents.json") as file:
    data = json.load(file)

# 📦 Data extraction
training_sentences = []
training_labels = []
labels = []
responses = {}

for intent in data['intents']:
    for pattern in intent['patterns']:
        training_sentences.append(pattern)
        training_labels.append(intent['tag'])
    responses[intent['tag']] = intent['responses']
    if intent['tag'] not in labels:
        labels.append(intent['tag'])

number_of_classes = len(labels)
print("Number of classes:", number_of_classes)

# 🎯 Encode labels
label_encoder = LabelEncoder()
training_labels_encoded = label_encoder.fit_transform(training_labels)

# 🧠 Save label encoder
with open("label_encoders.pkl", "wb") as encoder_file:
    pickle.dump(label_encoder, encoder_file, protocol=pickle.HIGHEST_PROTOCOL)

# 🗣️ Tokenizer (PyTorch-style)
class SimpleTokenizer:
    def __init__(self, num_words=1000, oov_token="<OOV>"):
        self.num_words = num_words
        self.oov_token = oov_token
        self.word_index = {oov_token: 1}
    
    def fit_on_texts(self, texts):
        word_freq = defaultdict(int)
        for text in texts:
            for word in re.findall(r"\w+", text.lower()):
                word_freq[word] += 1
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        for i, (word, _) in enumerate(sorted_words[:self.num_words - 1], start=2):
            self.word_index[word] = i

    def texts_to_sequences(self, texts):
        return [[self.word_index.get(word, 1) for word in re.findall(r"\w+", text.lower())] for text in texts]

def pad_sequences(sequences, maxlen):
    return np.array([
        seq[:maxlen] + [0]*(maxlen - len(seq)) if len(seq) < maxlen else seq[:maxlen]
        for seq in sequences
    ])

# 🧪 Tokenization and padding
vocab_size = 1000
embedding_dim = 16
max_len = 20

tokenizer = SimpleTokenizer(num_words=vocab_size)
tokenizer.fit_on_texts(training_sentences)
sequences = tokenizer.texts_to_sequences(training_sentences)
padded_sequences = pad_sequences(sequences, max_len)

# 💾 Save tokenizer
with open("tokenizer.pkl", "wb") as f:
    pickle.dump(tokenizer, f, protocol=pickle.HIGHEST_PROTOCOL)

# 📊 Dataset class
class ChatDataset(Dataset):
    def __init__(self, inputs, targets):
        self.inputs = torch.tensor(inputs, dtype=torch.long)
        self.targets = torch.tensor(targets, dtype=torch.long)

    def __len__(self):
        return len(self.inputs)

    def __getitem__(self, idx):
        return self.inputs[idx], self.targets[idx]

dataset = ChatDataset(padded_sequences, training_labels_encoded)
dataloader = DataLoader(dataset, batch_size=4, shuffle=True)

# 🏗️ PyTorch Model
class ChatModel(nn.Module):
    def __init__(self, vocab_size, embedding_dim, output_dim):
        super(ChatModel, self).__init__()
        self.embedding = nn.Embedding(vocab_size + 2, embedding_dim, padding_idx=0)
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.fc1 = nn.Linear(embedding_dim, 16)
        self.fc2 = nn.Linear(16, 16)
        self.output = nn.Linear(16, output_dim)

    def forward(self, x):
        x = self.embedding(x)               # (batch_size, seq_len, embedding_dim)
        x = x.permute(0, 2, 1)              # (batch_size, embedding_dim, seq_len)
        x = self.pool(x).squeeze(-1)        # (batch_size, embedding_dim)
        x = torch.relu(self.fc1(x))
        x = torch.relu(self.fc2(x))
        return self.output(x)

# 🧠 Model prep and training
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = ChatModel(vocab_size, embedding_dim, number_of_classes).to(device)

criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

for epoch in range(100):
    for batch_x, batch_y in dataloader:
        batch_x, batch_y = batch_x.to(device), batch_y.to(device)
        optimizer.zero_grad()
        outputs = model(batch_x)
        loss = criterion(outputs, batch_y)
        loss.backward()
        optimizer.step()
    if (epoch + 1) % 10 == 0:
        print(f"Epoch {epoch+1}, Loss: {loss.item():.4f}")

# 💾 Save model
torch.save(model.state_dict(), "chat_model.pt")
print("Model saved as chat_model.pt")