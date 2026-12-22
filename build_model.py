import sys
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers

old, head_file, out = sys.argv[1:]
base = keras.models.load_model(old, compile=False).layers[0]
pooled = keras.applications.DenseNet121(weights=None, include_top=False, input_shape=(224, 224, 3), pooling="avg")
pooled.set_weights(base.get_weights())
pooled.trainable = False
head = keras.Sequential([
    keras.Input(shape=(1024,)),
    layers.BatchNormalization(),
    layers.Dense(256, activation="relu"),
    layers.Dropout(0.5),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.3),
    layers.Dense(8, activation="softmax"),
], name="classifier_head")
z = np.load(head_file)
head.set_weights([z[f"arr_{i}"] for i in range(len(z.files))])
inp = keras.Input(shape=(224, 224, 3))
keras.Model(inp, head(pooled(inp)), name="DenseNet121_AttackClassifier").save(out)
