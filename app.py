from flask import Flask, request, redirect, render_template
from pymongo import MongoClient
import random, string
app=Flask(__name__)
client=MongoClient('mongodb://localhost:27017') 
db=client['urlshortener']
collection=db['urls']
def generate_code(length=6):
    chars=string.ascii_letters+string.digits
    while True:
        code=''.join(random.choices(chars,k=length))
        if not collection.find_one({'short_code':code}):
            return code
@app.route('/',methods=['GET','POST'])
def index():
    if request.method=='POST':
        long_url=request.form['long_url']
        existing=collection.find_one({'long_url':long_url})
        if existing:
            short_url=request.host_url+existing['short_code']
            return render_template('index.html',short_url=short_url)
        short_code=generate_code()
        collection.insert_one({'long_url':long_url,'short_code':short_code})
        short_url=request.host_url+short_code
        return render_template('index.html',short_url=short_url)
    return render_template('index.html')
@app.route('/<short_code>')
def redirect_to_url(short_code):
    data=collection.find_one({'short_code':short_code})
    if data:
        return redirect(data['long_url'])
    return 'Invalid URL',404
if __name__=='__main__':
    app.run(debug=True)
