Your Call Me Maybe project has six major parts:
1. Input parser — Reads the user's prompts and available function definitions from JSON files.
2. LLM integration — Communicates with Qwen3-0.6B through the provided SDK.
3. Function selection — Gets the LLM to choose the appropriate function.
4. Argument extraction — Identifies the arguments and their correct types.
5. Constrained decoder — Controls which tokens the LLM can generate, ensuring the result is valid JSON that follows the function's schema.
6. Output and testing — Writes the results, handles errors, and checks accuracy and performance.    


----------------------------------------------------------------

Tokenization: Text is split into tokens. A token can be a whole word, part of a word, a space, or even multiple characters or words.

Token IDs: Each token gets an integer ID. For example, "hello" could have ID 15339 (depending on the tokenizer).

Embeddings: That ID is used to look up a vector of numbers that represents the token in a form the neural network can process.

Neural network: The numbers pass through layers of artificial neurons. The network's weights and biases determine how those numbers are transformed.

Training: The model predicts the next token, compares its prediction with the correct token, and adjusts its weights and biases to reduce the error.

---------------------

think of neural network as some sort of coordinate system. a xyt...z (n Dimention) coordinate. 

numebrs in embedded table represent coordinates of where a word belongs in this n Dimentional neurla network space. 
the better prediciton of where it belongs the more accurate the model.

-----------------

Qwen's job is to identify BOTH the function and its arguments. Your job is to guide and validate that process.

:
1. You: Read the user's request and the available function definitions from JSON files.
2. You: Give Qwen the request and descriptions of the available functions.
3. SDK: Convert that text into token IDs using encode().
4. Qwen: Predict which function matches the request and what arguments it needs.
5. You: Implement constrained decoding to restrict Qwen's output to valid JSON that follows the function's parameter schema.

------
"What is the sum of 2 and 3?"

The expected result includes:
{
  "name": "fn_add_numbers",
  "parameters": {
    "a": 2.0,
    "b": 3.0
  }
}
-------------