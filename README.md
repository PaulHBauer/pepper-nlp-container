# Natural Language Processing Container for Question Answering

> **Bachelor's thesis artifact.** This is the server / NLP backend of a two-part system for the Pepper humanoid robot.
> Companion repository (Android robot client): [pepper-speech-interface](https://github.com/PaulHBauer/pepper-speech-interface).

## Project description
This project implements a transformer based question-answering application which can be accessed via a REST api.
Using the haystack framework and transformer models from HuggingFace, this project contains multiple pipelines for indexing
documents into a document store, retrieve information from there based on a given query and generating an answer sentence.

PDF documents can be added through an indexing pipeline which cleans the data and then adds the documents to a SQL database.
After changing the database, an index will be calculated from FAISS (Facebook AI Similarity Search) library to enable
efficient similarity search. Requests can then be processed with the query-pipeline, in which the retriever model searches
for information, the reader model extracts the exact information piece and the prompt node component generates an answer sentence.
The system is equipped to handle queries in either textual or audio formats. For voice-based submissions, the whisper model
is used to transcribe the audio, which is then forwarded to the query-pipeline for generating an answer.

## Deployment with docker
1. First clone this repository with `git clone` command
2. Adjust the [database settings](#manage-database) and [choose the desired model configuration](#model-configuration) 
3. Build the docker image with:
    ```
    docker build -t <image-name>
    ```
4. After building the image, check your images with:
    ```
    docker images
    ```
5. Run the container with:
    ```
    docker run -d -p 8080:5000 --name <container-name> <image-id>
    ```
   You can choose any available port on your device to use (in this case, port 8080 has been selected), but the port 5000 for the container is predetermined and should not be changed. 

6. Alternatively to step 1-4 you can use the `docker pull` command and use an already built image from dockerhub. On the [dockerhub account paulhbauer](https://hub.docker.com/u/paulhbauer) the image `paulhbauer/nlp-container-internal-db` can be found, which uses an internal database and the smallest model configuration (for more information on that, look at [database settings](#manage-database) and [model configuration](#model-configuration)). 

## Installation without docker
1. First clone this repository with `git clone` command
2. Ensure that python 3.10 is installed on your device by checking:
    ```
    python3 --version
    ```
3. Install the required packages:
    ```
    pip install -r requirements.txt
    ```
4. Additionally, install pymysql and whisper:
    ```
    pip install pymysql
    pip install -U openai-whisper
    ```
   Please take note: Upon installing `openai-whisper`, an error might be raised stating: "pip's dependency resolver does
not currently take into account all packages that are installed. [...]."
This error is related to the presence of the packages `numpy` and `tiktoken`, which are essential for both
haystack and whisper, but they need to be in different versions. However, you can disregard this error and proceed to
utilize the versions that whisper has modified to (`numpy==1.24.4`, `tiktoken==0.3.1`). Rest assured, haystack is also
compatible with these versions and will function smoothly.
5. Final step: Verify the presence of ffmpeg (which is needed for the whisper model) by using:
    ```
    ffmpeg --version  
    ```
    In case no response is generated, proceed to install ffmpeg using the following command:
    ```
    sudo apt-get install ffmpeg
    ```
6. Adjust the [database settings](#manage-database) and [choose the desired model configuration](#model-configuration) 
7. Run the application, for that start the uvicorn server with:
    ```
    python3 -m uvicorn app.main:app
    ```

## Usage
After launching the application you can inspect the REST api with:
```
http://<host>:<port>/docs/

# for example:
http://localhost:8080/docs/
```
![REST api](documentation-images/rest-api.png){: width="750" height="640"}

Go to the pepper-docs website to modify the underlying document base and test the functionality by querying the system:
```
http://<host>:<port>/pepper-docs/

# for example:
http://localhost:8080/pepper-docs/
```
The credentials for authentication are configured through the `REST_AUTH_USERNAME` and `REST_AUTH_PASSWORD` environment variables (see `constants_system.py` and `template.env`). Set your own values before deploying.

![REST api](documentation-images/documents.png){: width="750" height="640"}
![REST api](documentation-images/website-chat.png){: width="750" height="640"}

## Manage database
Two database connection options are available. You can select from:
- Internal database
- External database

The internal database manages itself using an internally stored `.db` file. An external database needs to be specified
in the `constants_db.py` file and must be a database supported by `SQLAlchemy`
(such as SQLite, MySQL, PostgreSQL, Oracle, MariaDB, and more).

To configure database settings, edit the `constants_db.py` file as follows:

```
# Specifies whether the program should create and manage an internal database
# or attempt to access an external database. Set this variable to True to use an external db or to False for using an internal db.
# By default, it selects an external db when running on Linux and an internal db when running on Mac / Windows.
EXTERNAL_DB_BOOL

# Define the external database parameters here
_EXTERNAL_DB_CONFIG = {'user', 'password', ...}

# Configured automatically
_Internal_DB_PATH 
```
This allows you to customize the database behavior based on your requirements.


## Model configuration
The different models are included in a modular basis so you can easily configure which models or model sizes should be used. For that define the models in `constants_system.py`.
```
# constants_system.py

RETRIEVER_MODEL: RetrieverModel = RetrieverModel.SENTENCE_TRANSFORMER_MULTI_QA_MPNET
READER_MODEL: ReaderModel = ReaderModel.ROBERTA_SQUAD2_BASE_124M
PROMPT_NODE_MODEL: PromptNodeModel = PromptNodeModel.FLAN_T5_SMALL_80M
WHISPER_MODEL = WhisperModel.EN_TINY_39M
```
All model classes (`RetrieverModel, ReaderModel, PromptNodeModel, WhisperModel`) are enums, so you can just look through the entries and change the model by selecting another enum entry. Introducing new model options by adding new enum entries is also possible, before doing that please check the compatibility of your model with the framework on [Haystack](https://docs.haystack.deepset.ai/docs/intro). 
```
# Recommendation for AIFB MLPC
- Retriever:  SENTENCE_TRANSFORMER_MULTI_QA_MPNET,
              RETRIEVER_MULTIHOP_BOOL = False
- Reader:     ROBERTA_SQUAD2_LARGE_354M
- PromptNode: PromptNodeModel.FLAN_T5_LARGE_750M
- Whisper:    WhisperModel.EN_TINY_39M
```


## File storage & RAM
- When using this project, large transformer models will be downloaded. The downloaded models are stored under `/home/<user>/.cache/` by default, primarily in the `huggingface` and `torch` folders.
To locate these models files, search for large files with:
    ```
    find /home/ -type f -size +400M -exec du -h {} +
    ```
    which will print out all file paths to files with a size of more than 400MB.
- Additionally, you have the option to designate a storage location for the models you download. This can be achieved by manually configuring the HuggingFace Home environment variable:
    ```
    import os
    os.environ['HF_HOME'] = '<desired-path>'
    ```
- If you're using a GPU from Nvidia, check the current RAM usage with the following command:
    ```
    nvidia-smi
    ```

## Troubleshooting
- If any issues occur, check your installed python version first! Python >=`3.10` should be installed!
    ```
    python3 --version
    # or
    python --version
    ```
- If the warning `NumbaDeprecationWarning` is not suppressed:
   - Go to `<Python-install-path>/site-packages/whisper/timing.py`
   - Insert: `@numba.jit(nopython=True)` before `def backtrace` in line 58

## Credits

Implementation within the context of the Bachelor's thesis "Optimization of the dialogue between humans and humanoid robots 
using natural language processing" at AIFB institute by [Paul Bauer](mailto:paulhendrik.bauer@gmail.com?subject=Request%20NLP%20Container).


