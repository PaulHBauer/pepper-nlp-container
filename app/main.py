import os
import warnings

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jose import jwt
from numba import NumbaDeprecationWarning
from sqlalchemy.exc import SAWarning
from starlette import status
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app import constants_db, constants_system
from app.haystack_framework.haystack_interface import HaystackInterface
from app.haystack_framework.input_output import IOManagement
from app.haystack_framework.querying.response import Response
from app.speech_to_text.speech_to_text import SpeechToTextModule

# Supress certain warnings
warnings.filterwarnings("ignore", category=UserWarning, message="TypedStorage is deprecated")
warnings.filterwarnings("ignore", category=SAWarning)
warnings.filterwarnings("ignore", category=NumbaDeprecationWarning)

# Initialize external database
# DatabaseManagement.restore_database()

# Initialize system
IOManagement.print_out("Building up HaystackInterface (this usually takes about 5-10 sec)")
system = HaystackInterface()
speech_to_text = SpeechToTextModule()
app = FastAPI()

# Handling cors
# Needed when PepperDocs website is running externally (e.g. in docker)
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Referencing files and configure templates for running the PepperDocs website
base_path = os.path.dirname(os.path.abspath(__file__))
app.mount(base_path + "/pepper_docs/static", StaticFiles(directory=base_path + "/pepper_docs/static"),
          name="static")
templates = Jinja2Templates(directory=base_path + "/pepper_docs/templates/")


# Define a route for the PepperDocs website
@app.get("/pepper-docs")
async def home(request: Request):
    return templates.TemplateResponse("index.html", context={"request": request})


# Login for modifying documents
authentication_schema = OAuth2PasswordBearer(tokenUrl="login")
USERNAME = constants_system.REST_AUTH_USERNAME
PASSWORD = constants_system.REST_AUTH_PASSWORD


@app.post("/login")
async def login(data: OAuth2PasswordRequestForm = Depends()):
    if data.username == USERNAME and data.password == PASSWORD:
        access_token = jwt.encode({"user": data.username}, key=constants_system.JWT_SECRET_KEY)
        return {"access_token": access_token, "token_type": "bearer"}
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Incorrect username or password",
                        headers={"WWW-Authenticate": "Bearer"})


@app.get("/query/simple/{query}")
async def query_simple(query: str):
    return system.simple_query(query=query)


# Returns an DetailedAnswer or DetailedError object
@app.get("/query/complex/{query}")
async def query_complex(query: str):
    return system.complex_query(query=query)


@app.get("/documents/list/")
async def get_items():
    return system.list_documents()


@app.post("/documents/add/", dependencies=[Depends(authentication_schema)])
async def upload_pdf(name: str, file: UploadFile = File(...)):
    try:
        with open(f"{constants_db.UPLOAD_DIRECTORY}{file.filename}", "wb") as pdf_file:
            pdf_file.write(file.file.read())
            result: str = system.modify_document_store(
                add_documents=[(name, f"{constants_db.UPLOAD_DIRECTORY}{file.filename}")])
            os.remove(f"{constants_db.UPLOAD_DIRECTORY}{file.filename}")
            return result
    except (FileNotFoundError, IOError, PermissionError):
        return JSONResponse(content={"message": "pdf upload failed. Please verify the integrity of the attached file."},
                            status_code=400)


@app.post("/documents/remove/", dependencies=[Depends(authentication_schema)])
async def remove_pdf(names_seperated_by_comma: str):
    extracted_names: [str] = [name.strip() for name in names_seperated_by_comma.split(",")]
    return system.modify_document_store(delete_documents=extracted_names)


# Returns an DetailedAnswer or DetailedError object
@app.post("/query/audio/")
async def query_audio(file: UploadFile = File(...)):
    try:
        with open(f"{constants_db.UPLOAD_DIRECTORY}{file.filename}", "wb") as audio_file:
            audio_file.write(file.file.read())
            transcription: str = speech_to_text.transcribe(f"{constants_db.UPLOAD_DIRECTORY}{file.filename}")  # TODO: Error will returned as normal query!
            result: Response = system.complex_query(query=transcription)
            os.remove(f"{constants_db.UPLOAD_DIRECTORY}{file.filename}")
            return result
    except (FileNotFoundError, IOError, PermissionError):
        return JSONResponse(content={"message": "audio file upload failed. Please verify the integrity of the "
                                                "attached file."}, status_code=400)
