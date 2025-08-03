from flask import Flask, request, jsonify
import flask
import sqlite3
import json

app = Flask(__name__)

conn = sqlite3.connect('users.db', check_same_thread=False)
cursor = conn.cursor() 


@app.route('/')
def home():
    return "User Management System"

@app.route('/users', methods=['GET'])
def get_all_users():
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    return str(users)

@app.route('/user/<user_id>', methods=['GET'])
def get_user(user_id):
    query = "SELECT * FROM users WHERE id = ?"
    cursor.execute(query, (user_id,))
    user = cursor.fetchone()
    
    if user:
        return str(user)
    else:
        return "User not found"

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_data()
    data = json.loads(data)
    
    name = data['name']
    email = data['email']
    password = data['password']
    query = "INSERT INTO users (name, email, password) VALUES (?, ?, ?)"
    cursor.execute(query, (name, email, password))
    conn.commit()
    
    print("User created successfully!")
    return "User created"

@app.route('/user/<user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_data()
    data = json.loads(data)
    
    name = data.get('name')
    email = data.get('email')
    
    if name and email:
        query = "UPDATE users SET name = ?, email = ? WHERE id = ?"
        cursor.execute(query, (name, email, user_id))
        conn.commit()
        return "User updated"
    else:
        return "Invalid data"

@app.route('/user/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    query = "DELETE FROM users WHERE id = ?"
    cursor.execute(query, (user_id,))
    conn.commit()

    print("User %s deleted" % user_id)
    return "User deleted"

@app.route('/search', methods=['GET'])
def search_users():
    name = request.args.get('name')
    
    if not name:
        return "Please provide a name to search"

    search_pattern = "%{name}%".format(name=name)
    query = "SELECT * FROM users WHERE name LIKE ?"
    
    cursor.execute(query, (search_pattern,))
    users = cursor.fetchall()
    return str(users)

@app.route('/login', methods=['POST'])
def login():
    data = json.loads(request.get_data())
    email = data['email']
    password = data['password']

    query = "SELECT * FROM users WHERE email = ? AND password = ?"
    
    cursor.execute(query, (email, password))
    user = cursor.fetchone()
    
    if user:
        return jsonify({"status": "success", "user_id": user[0]})
    else:
        return jsonify({"status": "failed"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5009, debug=True)