import os
from recruitai import create_app
from waitress import serve

app=create_app()
if __name__=='__main__':
    port=int(os.getenv('PORT','5000'))
    print(f'RecruitAI PID={os.getpid()} URL=http://127.0.0.1:{port}',flush=True)
    serve(app,host='127.0.0.1',port=port,threads=8,max_request_body_size=10*1024*1024)
