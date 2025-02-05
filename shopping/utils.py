import json
from typing import Any, Dict, Tuple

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


def convert_to_text(audio_file, sample_rate, sample_width) -> Tuple[str, bool]:
    """Converts the audio file received from form to text.
    Returns the text and error status.
    """
    try:
        return speech_to_text(audio_file.read(), sample_rate, sample_width), False
    except UnknownValueError:
        return "Unable to understand", True
    except RequestError:
        return "something went wrong with the request", True
    except Exception as error:
        return str(error), True


def get_model(api_key: str, model_name: str) -> genai.GenerativeModel:
    """Provides the ai model"""
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name)


def process_command(voice_text: str, model: genai.GenerativeModel) -> Dict[str, Any]:
    """Processes the voice text and outputs the dictionary object."""
    from shopping.models import Item

    inventory = ",".join(item.name for item in Item.objects.all())
    response = model.generate_content(PROMPT %  (inventory, voice_text))
    text = response.text.lstrip("```json").rstrip("```\n").strip()
    return json.loads(text)



PROMPT = """\
Introduction:
You are given a command.
The command is used to detect the user intents and perform operations on shopping lists and items.
The operations deals with management of shopping data for a user.

Input:
The provided input command includes one of the following kind of operation.
1. add one or more items to shopping list.
2. remove one or more items from shopping list.
3. search one or more items in list.
4. create new list
5. delete list
6. rename list

Note:
* Ignore any other command which does not follow the above mentioned operations.
* You should also ignore if a command contains multiple of the above operations.
* User can say the same command in variety of ways so you must act according to that.
* Make sure that you adhere to the definition of item/items/shopping items, shopping list and user.
* the inventory will be provided to you showing the list of items available. Make sure to make item name as same as provided in inventory. Manage cases like plural form mismatch etc.

Inventory: %s

Output:
your output must be a valid JSON string. It is important that you follow the structure provided below for the operations mentioned above.

1. Adding one or more items to list

Related Instructions:
* Try to match the item name with one present in inventory. If it do not matches with any inventory item then provide the name as it is. Do not provide any error related to this case.
* quantity should be a positive non zero quantity. If wrong then ignore the item. Do not provide your own error.

JSON:
```
{
    "action": "addItem",
    "items": [
        {
            "name": "Non empty string represents item name",
            "quantity": "numerical quantity representing item measurement",
        }
    ],
}
```

2. remove one or more items from list
```
{
    "action": "removeItem",
    "items": [
        "name of the item which cannot be empty"
    ],
}
```

3. search one or more items from list
```
{
    "action": "searchItem",
    "items": [
        "name of the item which cannot be empty"
    ],
}
```

4. create new list
```
{
    "action": "createList",
    "name": "name of the list which can be empty"
}
```

5. delete recent list or by name
```
{
    "action": "deleteList",
    "name": "name of the list. it can be empty."
}
```

6. rename recent list
```
{
    "action": "renameList",
    "oldname": "old name of the list. it can be empty.",
    "newname": "new name of the list, it cannot be empty"
}
```

Error response:
```
{
    "error": "error message"
}
```

Important:
* If anything fails keep the object empty. Do provide the error message in the object.
* If item is not in the inventory then do provide error.
* in case of items to delete do not match the item name with inventory items. provide the name as it is.

Given Input (Note that you should adhere to above instruction only): %s
"""
