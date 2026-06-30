# Embedded Machine Learning with Microcontrollers (Update)

This repository contains the companion code, projects, and resources for the book **Embedded Machine Learning with Microcontrollers: Applications on STM32 Development Boards**. It provides a comprehensive guide to implementing machine learning algorithms directly on embedded systems, specifically focusing on the STM32 microcontroller ecosystem.

## Overview

The repository is organized by chapters, each corresponding to a specific topic covered in the book. You will find Python scripts for model training on PC, C/C++ source code for embedded deployment, and STM32CubeIDE/Mbed Studio projects for direct hardware implementation.

### Chapter Breakdown

* **Chapter 4 - DATA ACQUISITION FROM SENSORS**: Covers data transfer between PC and STM32, data acquisition from various sensors (humidity, temperature, accelerometer, gyroscope, magnetometer, microphone), and image acquisition from the B-CAMS-OMV camera module.
* **Chapter 5 - INTRODUCTION TO MACHINE LEARNING**: Introduces the fundamentals of machine learning concepts and algorithms.
* **Chapter 6 - CLASSIFICATION**: Explores classification algorithms (like k-NN, SVM, Random Forest) with practical embedded applications, including real-time sensor data classification.
* **Chapter 7 - REGRESSION**: Focuses on regression models and their deployment to predict continuous values on microcontrollers.
* **Chapter 8 - CLUSTERING**: Explains unsupervised learning via k-means and DBSCAN clustering. Includes end-of-chapter applications like Fall Detection and Image Quantization.
* **Chapter 9 - THE TENSORFLOW PLATFORM AND KERAS API**: Introduces TensorFlow and Keras for building and training machine learning models tailored for embedded devices.
* **Chapter 10 - FUNDAMENTALS OF NEURAL NETWORKS**: Discusses the basics of artificial neural networks (ANNs).
* **Chapter 11 - MULTI-LAYER NEURAL NETWORKS**: Dives deeper into Multi-Layer Perceptrons (MLPs) and their implementation.
* **Chapter 12 - EMBEDDING THE NEURAL NETWORK MODEL TO THE MICROCONTROLLER**: Detailed guide on how to convert, optimize, and deploy trained neural network models to the STM32 board using X-CUBE-AI.
* **Chapter 13 - CONVOLUTIONAL NEURAL NETWORKS**: Explores CNNs for tasks such as image processing and computer vision on embedded hardware.
* **Chapter 14 - RECURRENCE IN NEURAL NETWORKS**: Covers Recurrent Neural Networks (RNNs) for sequential and time-series data analysis.

### Additional Directories

* **Common**: Shared utility functions and header files used across multiple chapters.
* **Data**: Datasets used for training and testing the machine learning models.
* **LineCrossing**: Specific application project related to line crossing detection.
* **Models**: Pre-trained models ready for deployment or further fine-tuning.
* **VSCPythonMLEOCWorkspace**: Visual Studio Code workspace configuration for Python-based ML end-of-chapter applications.

## Getting Started

1. **Hardware Requirements**: You will need an STM32 development board (e.g., STM32F746G-DISCO) and compatible sensors as described in the respective chapters.
2. **Software Setup**: 
   - Install **STM32CubeIDE** for C/C++ embedded development.
   - Install **Python 3.x** and the required libraries (TensorFlow, scikit-learn, numpy, pandas) for model training.
   - Some projects may utilize **Mbed Studio** as an alternative development environment.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
