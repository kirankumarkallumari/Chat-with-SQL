from urllib.parse import quote_plus
import streamlit as st
from pathlib import Path
# from langchain_community.agent_toolkits.sql.base import create_sql_agent
# from langchain_community.sql_database import SQLDatabase
from langchain_community.utilities.sql_database import SQLDatabase
# from langchain.agents import AgentType
from langchain_classic.agents import AgentType
from langchain_community.callbacks import StreamlitCallbackHandler
from langchain_community.agent_toolkits import create_sql_agent,SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3
from langchain_groq import ChatGroq

st.set_page_config(page_title="Langchain: Chat with SQL DB", page_icon="🧊")
st.title("🤡 Langchain: Chat with SQL DB 🖕")

LOCALDB = "USE_LOCALDB"
MYSQL = "USE_MYSQL"

radio_opt = ["Use Sqlite 3 Database- student.db","connect to youe SQL Database"]

selected_opt = st.sidebar.radio(label="Choose the DB which you want to chat",options=radio_opt)

if radio_opt.index(selected_opt)==1:
    db_uri = MYSQL
    mysql_host = st.sidebar.text_input("provide My SQL Host")
    mysql_user = st.sidebar.text_input("MYSQL User")
    mysql_password = st.sidebar.text_input("MYSQL Password",type="password")
    mysql_db = st.sidebar.text_input("MYSQL database")

else:
    db_uri = LOCALDB

api_key=st.sidebar.text_input(label="Groq API KEY",type="password")

if not db_uri:
    st.info("Please enter the database info and uri")
if not api_key:
    st.info("please provide api key")


##LLM model
llm = ChatGroq(api_key=api_key,model_name="llama-3.3-70b-versatile",streaming=True)


# @st.cache_resource(ttl="2h")
# def configure_db(db_uri,mysql_host=None,mysql_user=None,mysql_password=None):
#     if db_uri==LOCALDB:
#         db_filepath= (Path(__file__).parent/"student.db").absolute()
#         print(db_filepath)
#         creator = lambda: sqlite3.connect(f"file:{db_filepath}?mode=ro",uri=True)
#         return SQLDatabase(create_engine("sqlite:///",creator=creator))
    
#     elif db_uri==MYSQL:
#         if not (mysql_host and mysql_user and mysql_password and mysql_db):
#             st.error("please provide all Mysql connection details")
#             st.stop()
        
#         return SQLDatabase(create_engine(f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}:3306/{mysql_db}"))

from urllib.parse import quote_plus

@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_user=None, mysql_password=None, mysql_db=None):
    if db_uri == LOCALDB:
        db_filepath = (Path(__file__).parent / "student.db").absolute()
        creator = lambda: sqlite3.connect(f"file:{db_filepath}?mode=ro", uri=True)
        return SQLDatabase(create_engine("sqlite:///", creator=creator))

    elif db_uri == MYSQL:
        if not (mysql_host and mysql_user and mysql_password and mysql_db):
            st.error("please provide all Mysql connection details")
            st.stop()

        raw_host = mysql_host.strip()

        # URL-encode the password so special chars like @ don't break the URL
        safe_password = quote_plus(mysql_password)

        conn_url = f"mysql+mysqlconnector://{mysql_user}:{safe_password}@{raw_host}:3306/{mysql_db}"
        st.write("DEBUG conn_url:", conn_url)  # you can remove this later

        engine = create_engine(conn_url)
        return SQLDatabase(engine)





if db_uri == MYSQL:
   db = configure_db(db_uri,mysql_host,mysql_user,mysql_password,mysql_db)
else:
    db = configure_db(db_uri)
    


##toolkit
##im actually using llm model,hey pls display all the records of db
#  to use the all records then llm model creates query then with the help of query 
# we try to interact with db this work will be done with toolkit

toolkit = SQLDatabaseToolkit(db=db,llm=llm)

agent = create_sql_agent(
    llm = llm,
    toolkit=toolkit,
    verbose=True,
    agent_type= AgentType.ZERO_SHOT_REACT_DESCRIPTION
)
if "messages" not in st.session_state or st.sidebar.button("Clear message history"):
    st.session_state["messages"]= [{"role":"assistant","content":"How can i Help you?"}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])


user_query = st.chat_input(placeholder="Ask anything from Database")

if user_query:
    st.session_state.messages.append({"role":"user","content": user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback=StreamlitCallbackHandler(st.container())
        response = agent.run(user_query,callbacks=[streamlit_callback])
        st.session_state.messages.append({"role":"assistant","content":response})
        st.write(response)