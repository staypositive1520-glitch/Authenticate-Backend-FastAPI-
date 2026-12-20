from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI,Depends
app=FastAPI()
origins = ["http://localhost:5173"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
from passlib.context import CryptContext
context = CryptContext(schemes=["bcrypt"],deprecated =['auto'])
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
scheme = OAuth2PasswordBearer(tokenUrl="token")
from pydantic import BaseModel
class Token(BaseModel):
    access_token:str
    token_type:str
db={
    'arpita':{
        'username':'arpita',
        'email':'arpita@mail.com',
        'hash':'$2b$12$0PHQR1nxy1S/V6amM//xvuc3C2dAnNKTGqpQyrVYiYG2c4V05KSwi'
    }
}
def verify(plain,hash):
    return context.verify(plain,hash)
def hash_pswd(plain):
    return context.hash(plain)
def get_user(db,username):
    return db[username]
def authenticate(db,username,password):
    user=get_user(db,username)
    return verify(password,user['hash'])
import jwt
from datetime import datetime,timedelta
def create_token(data):
    issue=datetime.now().timestamp()
    exp=(datetime.now()+timedelta(minutes=2)).timestamp()
    data.update({'iat':issue,
                 'exp':exp})
    token= jwt.encode(data,'secret',algorithm="HS256")
    return token

async def get_current_user(token=Depends(scheme)):
    data=jwt.decode(token,'secret',algorithms="HS256")
    user=get_user(db,data['sub'])
    return user

@app.post('/token',response_model=Token)
async def login(form:OAuth2PasswordRequestForm=Depends()):
    if authenticate(db,form.username,form.password):
        token=create_token({'sub':form.username})
    return {"access_token": token, "token_type": "bearer"}
import os
from fastapi.responses import StreamingResponse
os.environ["GOOGLE_API_KEY"]="xxxxxxxx"
from langchain_google_genai import ChatGoogleGenerativeAI
model = ChatGoogleGenerativeAI(
    model='gemini-2.5-flash-lite')
async def stream(msg):
    async for chunk in model.astream(msg):
        content=chunk.content.replace('\n','<br>')
        yield f'data: {content}\n\n'
@app.get('/chat/{msg}')
async def chat(msg,user=Depends(get_current_user)):
    return StreamingResponse(stream(msg),media_type='text/event-stream')
#print(hash_pswd('1234'))