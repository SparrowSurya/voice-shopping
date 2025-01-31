import json
from typing import Any, Dict

import google.generativeai as genai
import speech_recognition as sr


UnknownValueError = sr.UnknownValueError # unable to understand
RequestError = sr.RequestError # error with underlying API


def speech_to_text(audio_data: bytes, sample_rate: int = 16000, sample_width: int = 2) -> str:
    """Converts the given audio to text.

    Raises:
    * UnknownValueError - unable to undestand the audio
    * RequestError - error caused by underlying API
    """
    audio = sr.AudioData(audio_data, sample_rate, sample_width)
    recognizer = sr.Recognizer()
    return recognizer.recognize_google(audio)


def get_model(api_key: str, model_name: str) -> genai.GenerativeModel:
    """Provides the ai model"""
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)


def process_command(voice_text: str, model: genai.GenerativeModel) -> Dict[str, Any]:
    """Processes the voice text and outputs the dictionary object."""
    response = model.generate_content(PROMPT + voice_text)
    text = response.text.lstrip("```json").rstrip("```\n").strip()
    print("Text:", text)
    return json.loads(text)



PROMPT = """\
Introduction:
You are given a voice command which has been converted to text for you. The voice command is used to perform operations on the shopping list.

Input:
It includes following types of operation:
1. add one or more items to shopping list.
2. remove one or more items from shopping list.
3. search one or more items in list.
4. create new list
5. delete list
6. rename list
7. count items in the list

Note: Ignore any other command which does not follow the above two operations or is a mix of above two operations. Make sure that user can say the same thing in different variations so you must act according to that.

Output:
your output must be a kind of JSON string output. Make sure that you follow the structure. Here is the struct for operations provided above:

1. adding one or more items to list
```
{
    "action": "addItem",
    "items": [
        {
            "name": "name of the item",
            "quantity": "quantity of the item (must be valid quantity)",
            "unit": "measurement unit for the item"
        }
    ],
    "suggestions": "a simple suggestion string suggesting the relevant items you can add. this should be provided when there are multiple items."
}
```

2. remove one or more items from list
```
{
    "action": "removeItem",
    "items": [
        "name of the item"
    ],
}
```

3. search one or more items from list
```
{
    "action": "searchItem",
    "items": [
        "name of the item"
    ],
}

4. create new list
```
{
    "action": "createList",
    "name": "name of the list (default is empty string)"
}
```

5. delete recent list or by name
```
{
    "action": "deleteList",
    "name": "name of the list otherwise keep it empty"
}
```

6. rename recent list
```
{
    "action": "renameList",
    "oldname": "old name of the list or keep it empty",
    "name": "new name of the list should not be empty, if empty then keep the object empty"
}
```

7. count items in recent list
```
{
    "action": "countItme",
    "name": "name of the list or keep it empty"
}
```


Note that you must add fields like
* 'quantity' - tells the quantity of item this can be integer or float but should be valid quantity.
* 'unit' - tells the unit of measurement this can be left empty but you must provide valid value if possible
* 'category' - tells the category of the item. Make sure you add the category correct or skip if cannot categorize. you may use hierarcy seperated by '/' character showing the top one at start and bottom one at last but do not make it more than 2 or 3.


Given Input (Note that the voice is already converted to text and should adhere to above instruction only):
"""
