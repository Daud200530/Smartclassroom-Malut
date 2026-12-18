
import tensorflow as tf
from tensorflow.keras import layers, Model


@tf.keras.utils.register_keras_serializable(package="Learnly")
class FMInteraction(layers.Layer):
    """Menghitung interaksi fitur tingkat dua pada FM."""

    def call(self, inputs):
        summed = tf.reduce_sum(inputs, axis=1)

        summed_square = tf.square(summed)
        square_summed = tf.reduce_sum(
            tf.square(inputs), axis=1
        )

        interaction = 0.5 * (
            summed_square - square_summed
        )

        return tf.reduce_sum(
            interaction, axis=1, keepdims=True
        )


def build_deepfm(
    categorical_features,
    numerical_features,
    vocab_sizes,
    embedding_dim=8
):
    inputs = {}
    embeddings = []
    linear_terms = []

    # Input dan embedding fitur kategorikal
    for feature in categorical_features:
        input_layer = layers.Input(
            shape=(1,),
            name=feature,
            dtype="int32"
        )

        inputs[feature] = input_layer

        # Embedding untuk interaksi FM dan DNN
        embedding = layers.Embedding(
            input_dim=vocab_sizes[feature],
            output_dim=embedding_dim,
            name=f"{feature}_embedding"
        )(input_layer)

        embeddings.append(embedding)

        # Linear component FM
        linear_embedding = layers.Embedding(
            input_dim=vocab_sizes[feature],
            output_dim=1,
            name=f"{feature}_linear"
        )(input_layer)

        linear_terms.append(
            layers.Flatten()(linear_embedding)
        )

    # Input fitur numerik
    numeric_input = layers.Input(
        shape=(len(numerical_features),),
        name="numerical_features"
    )

    inputs["numerical_features"] = numeric_input

    # FM second-order interaction
    stacked_embeddings = layers.Concatenate(axis=1)(
        embeddings
    )

    fm_output = FMInteraction(
        name="fm_interaction"
    )(stacked_embeddings)

    # Linear component
    categorical_linear = layers.Add()(linear_terms)

    numeric_linear = layers.Dense(
        1,
        use_bias=False,
        name="numeric_linear"
    )(numeric_input)

    linear_output = layers.Add()([
        categorical_linear,
        numeric_linear
    ])

    # Deep Neural Network component
    flattened_embeddings = [
        layers.Flatten()(embedding)
        for embedding in embeddings
    ]

    dnn_input = layers.Concatenate()(
        flattened_embeddings + [numeric_input]
    )

    x = layers.Dense(64, activation="relu")(dnn_input)
    x = layers.Dropout(0.2)(x)

    x = layers.Dense(32, activation="relu")(x)
    x = layers.Dropout(0.2)(x)

    dnn_output = layers.Dense(
        1,
        name="dnn_output"
    )(x)

    # Menggabungkan FM, linear, dan DNN
    combined = layers.Add(name="combined_output")([
        fm_output,
        linear_output,
        dnn_output
    ])

    output = layers.Activation(
        "sigmoid",
        name="recommendation_score"
    )(combined)

    model = Model(
        inputs=inputs,
        outputs=output,
        name="Learnly_DeepFM"
    )

    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=0.001
        ),
        loss="binary_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.AUC(name="auc")
        ]
    )

    return model
