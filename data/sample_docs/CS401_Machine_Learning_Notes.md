# CS401 - Introduction to Machine Learning
## Course Notes — Module 1: Foundations

### 1.1 What is Machine Learning?

Machine Learning (ML) is a branch of artificial intelligence that enables computer systems to learn from experience without being explicitly programmed. Rather than following pre-defined rules, ML systems identify patterns in data and improve their performance over time.

The field was formally defined by Arthur Samuel in 1959 as "the field of study that gives computers the ability to learn without being explicitly programmed." Tom Mitchell later provided a more formal definition: "A computer program is said to learn from experience E with respect to some class of tasks T and performance measure P, if its performance at tasks in T, as measured by P, improves with experience E."

### 1.2 Types of Machine Learning

**Supervised Learning**
In supervised learning, the algorithm learns from labeled training data. The model maps input features to output labels based on example input-output pairs. Common applications include:
- Email spam classification
- Image recognition
- House price prediction
- Medical diagnosis

Key algorithms: Linear Regression, Logistic Regression, Decision Trees, Support Vector Machines (SVM), Random Forests, Neural Networks.

**Unsupervised Learning**
Unsupervised learning works with unlabeled data, discovering hidden patterns or intrinsic structures. Applications include:
- Customer segmentation
- Anomaly detection
- Topic modeling
- Dimensionality reduction

Key algorithms: K-Means Clustering, DBSCAN, Principal Component Analysis (PCA), Autoencoders.

**Reinforcement Learning**
An agent learns by interacting with an environment, receiving rewards for correct actions and penalties for incorrect ones. Used in:
- Game playing (AlphaGo, Chess engines)
- Robotics control
- Self-driving vehicles
- Recommendation systems

### 1.3 The Machine Learning Pipeline

A typical ML project follows these stages:
1. **Problem Definition**: Clearly define the objective and success metrics
2. **Data Collection**: Gather relevant, representative data
3. **Data Preprocessing**: Clean, normalize, and transform data
4. **Feature Engineering**: Select or create informative features
5. **Model Selection**: Choose appropriate algorithms
6. **Training**: Fit the model on training data
7. **Evaluation**: Assess performance on held-out test data
8. **Deployment**: Integrate the model into production systems
9. **Monitoring**: Track performance over time

### 1.4 Key Concepts

**Overfitting and Underfitting**
Overfitting occurs when a model learns the training data too well, including noise, and performs poorly on new data. Underfitting occurs when the model is too simple to capture underlying patterns.

Techniques to prevent overfitting:
- Cross-validation
- Regularization (L1/Lasso, L2/Ridge)
- Dropout (for neural networks)
- Early stopping
- Data augmentation

**Bias-Variance Tradeoff**
Bias refers to the error from incorrect assumptions in the learning algorithm. High bias causes underfitting. Variance refers to sensitivity to small fluctuations in training data. High variance causes overfitting. The goal is to find the optimal balance between bias and variance.

**Training, Validation, and Test Sets**
- Training set (typically 70-80%): Used to train the model
- Validation set (10-15%): Used to tune hyperparameters
- Test set (10-15%): Used for final, unbiased evaluation

### 1.5 Evaluation Metrics

**Classification Metrics:**
- Accuracy = (TP + TN) / Total
- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- F1-Score = 2 × (Precision × Recall) / (Precision + Recall)
- AUC-ROC: Area under the Receiver Operating Characteristic curve

**Regression Metrics:**
- Mean Absolute Error (MAE)
- Mean Squared Error (MSE)
- Root Mean Squared Error (RMSE)
- R² Score (Coefficient of Determination)

### 1.6 Assignment 1 Requirements

Students must implement a classification pipeline using the provided dataset. Requirements:
- Data preprocessing with at least 3 techniques
- Implementation of 3 different classifiers
- Cross-validation with 5 folds
- Comprehensive evaluation report
- Code submission via GitHub

**Deadline**: End of Week 4

---

## Module 2: Neural Networks and Deep Learning

### 2.1 Artificial Neural Networks

Artificial Neural Networks (ANNs) are computing systems inspired by biological neural networks in animal brains. They consist of layers of interconnected nodes (neurons) that process information using connectionist approaches.

**Architecture:**
- Input layer: receives raw features
- Hidden layers: transform features through learned representations
- Output layer: produces final predictions

**Activation Functions:**
- ReLU (Rectified Linear Unit): f(x) = max(0, x) — most common for hidden layers
- Sigmoid: f(x) = 1/(1+e^(-x)) — used for binary classification output
- Softmax: converts logits to probabilities — used for multi-class output
- Tanh: f(x) = (e^x - e^(-x))/(e^x + e^(-x)) — zero-centered

### 2.2 Backpropagation

Backpropagation is the algorithm used to train neural networks. It computes the gradient of the loss function with respect to each weight by the chain rule of calculus, propagating errors backward through the network.

Steps:
1. Forward pass: compute predictions
2. Compute loss (e.g., cross-entropy for classification)
3. Backward pass: compute gradients
4. Update weights using gradient descent

### 2.3 Optimizers

- **Stochastic Gradient Descent (SGD)**: Updates weights using one sample at a time
- **Mini-batch SGD**: Uses small batches (16-256 samples) — most practical
- **Adam**: Adaptive learning rates; combines momentum and RMSProp; default choice
- **RMSProp**: Adapts learning rates based on recent gradient magnitudes

### 2.4 Exam Preparation — Key Topics

The midterm exam will cover:
1. Types of ML (supervised, unsupervised, reinforcement)
2. Bias-variance tradeoff
3. Overfitting prevention techniques
4. Neural network architecture and backpropagation
5. Evaluation metrics and their use cases

Practice questions will be released on the course portal two weeks before the exam.
