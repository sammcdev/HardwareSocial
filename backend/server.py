from flask import Flask, request, jsonify
from werkzeug.security import check_password_hash
from werkzeug.security import generate_password_hash
import jwt, os
import datetime
from datetime import datetime, timezone, timedelta
import db
import geminiModule as g
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
SECRET_KEY = os.getenv("SECRET_KEY")

from flask_cors import CORS
CORS(app)

# ------------------------------------------
# Account Management
# ------------------------------------------
@app.route('/api/login', methods=['POST'])
def login():
    # Get data
    data = request.get_json()
    usernameInput = data.get('username')
    passwordInput = data.get('password')
    userRecords = db.select('Users', ['username', 'password_hash', 'status'], 'WHERE username = %s', [usernameInput])
    # Make sure user data was found based
    if (userRecords != None and userRecords != []):
        # Check to see if the user's password hash matches what they sent
        passwordHash = userRecords[0][1]
        if check_password_hash(passwordHash, passwordInput):
            if userRecords[0][2] == 'banned':
                return jsonify({'message': 'User is banned.'}), 403
            token = jwt.encode(
            # Each token is valid for 30 minutes
            {'user': data['username'], 'exp': datetime.now(timezone.utc) + timedelta(minutes=30)},
            SECRET_KEY,
            algorithm='HS256'
        )
            return jsonify({'token': token}), 200
     
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/api/protected', methods=['GET'])
def protected():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return jsonify({'message': f"Welcome, {decoded['user']}!"}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
@app.route('/api/change/displayName', methods=['POST'])
def changeDisplayName():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'Retrieval Error.'}), 500
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid credentials.'}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing information.'}), 400
    newDP = data.get('display_name')
    if not newDP:
        return jsonify({'message': 'Missing information.'}), 400
    try:
        updatePwd = db.update("Users", ["display_name"], [newDP], "WHERE id = %s", [userID])
        return jsonify({'message': 'Name updated.'}), 200
    except:
        return jsonify({'message': 'Update Error.'}), 500
    
@app.route('/api/changepwd', methods=['POST'])
def changepwd():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'Retrieval Error.'}), 500
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid credentials.'}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing information.'}), 400
    oldPassword = data.get('password')
    newPassword = data.get('newPassword')
    confirmPassword = data.get('confirmPassword')
    if not oldPassword or not newPassword or not confirmPassword:
        return jsonify({'message': 'Missing some password.'}), 400
    if len(oldPassword) > 128 or len(newPassword) > 128 or len (confirmPassword) > 128:
        return jsonify({'message': 'Length limit exceeded.'}), 400
    if newPassword != confirmPassword:
        return jsonify({'message': 'New passwords do not match.'}), 400
    userRecords = db.select('Users', ['password_hash'], 'WHERE id = %s', [userID])
    # If the user can be logged in with the credentials, proceed.
    if (userRecords != None and userRecords != []) and check_password_hash(userRecords[0][0], oldPassword):
        # Generate a new hash and then update the DB for the user
        newHash = generate_password_hash(newPassword)
        try:
            updatePwd = db.update("Users", ["password_hash"], [newHash], "WHERE id = %s", [userID])
            return jsonify({'message': 'Password updated.'}), 200
        except:
            return jsonify({'message': 'Update Error.'}), 500
    return jsonify({'message': 'Invalid credentials.'}), 401

@app.route('/api/register', methods = ['POST'])
def register():
    # Get data
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing information.'}), 400
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    confirmPassword = data.get('confirmPassword')
    displayName = data.get('displayName') #, username)
    # Check to make sure necessary data is there
    if displayName == None:
        displayName = username
    if username == None:
        return jsonify({'message': 'Username is required.'}), 400
    if email == None:
        return jsonify({'message': 'Email is required.'}), 400
    if password == None:
        return jsonify({'message': 'Password is required.'}), 400
    if confirmPassword == None:
        return jsonify({'message': 'Confirmed Password is required.'}), 400
    if confirmPassword != password:
        return jsonify({'message': 'Passwords do not match.'}), 400
    # Checks for item length to prevent unnecessary index additions when creating a user fails
    checkUsername = db.select('Users', ['id'], 'WHERE username = %s', [username])
    checkEmail = db.select('Users', ['id'], 'WHERE email = %s', [email])
    if checkUsername != None and checkUsername != []:
        return jsonify({'message': 'Username is taken.'}), 400
    if checkEmail != None and checkEmail != []:
        return jsonify({'message': 'Email is in use.'}), 400
    # Make a new hash
    newHash = generate_password_hash(password)
    # Try to add the user to the DB
    if displayName:
        try:
            columns = ['username', 'display_name', 'email', 'password_hash', 'role', 'status']
            values = [username, displayName, email, newHash, 'user', 'active']
            db.insert('Users', columns, values)
            return jsonify({'message': f'User {username} registered successfully!'}), 201
        except Exception as e:
            print(f'Registration Error with {username} and {email}:', e)
            return jsonify({'message': 'Registration failed. Username or Email may be taken.'}), 409
    else:
        try:
            columns = ['username', 'email', 'password_hash', 'role', 'status']
            values = [username, email, newHash, 'user', 'active']
            db.insert('Users', columns, values)
            return jsonify({'message': f'User {username} registered successfully!'}), 201
        except Exception as e:
            print(f'Registration Error with {username} and {email}:', e)
            return jsonify({'message': 'Registration failed. Username or Email may be taken.'}), 409
    
@app.route('/api/user/profile/<int:userID>')
def viewProfile(userID):
    profile = db.select('Users', ['username', 'role', 'status', 'creation_date', 'display_name', 'bio', 'pfp_url'], 'WHERE id = %s', [userID])
    if profile != None and profile != []:
        item = profile[0]
        if item[2] != 'banned':
            return jsonify({'message':'User found.', 'user': {'username': item[0], 'role':item[1], 'creation_date': item[3], 'display_name': item[4], 
                                                      'bio': item[5], 'pfp_url':item[6]}}), 200
    return jsonify({'message': 'User not found.'}), 404

@app.route('/api/user/profile/personal')
def viewProfileViaToken():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    profile = db.select('Users', ['username', 'role', 'status', 'creation_date', 'display_name', 'bio', 'pfp_url'], 'WHERE id = %s', [userID])
    if profile != None and profile != []:
        item = profile[0]
        if item[2] != 'banned':
            return jsonify({'message':'User found.', 'user': {'username': item[0], 'role':item[1], 'creation_date': item[3], 'display_name': item[4], 
                                                      'bio': item[5], 'pfp_url':item[6]}}), 200
    return jsonify({'message': 'User not found.', 'user': {}}), 404

@app.route('/api/change/bio', methods=['POST'])
def changeBio():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'Retrieval Error.'}), 500
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid credentials.'}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({'message': 'Missing information.'}), 400
    newBio = data.get('bio')
    if not newBio:
        return jsonify({'message': 'Missing information.'}), 400
    if len(newBio) > 200:
        return jsonify({'message': 'Exceeds maximum length.'}), 400
    try:
        updatePwd = db.update("Users", ["bio"], [newBio], "WHERE id = %s", [userID])
        return jsonify({'message': 'Name updated.'}), 200
    except:
        return jsonify({'message': 'Update Error.'}), 500

@app.route('/api/user/role', methods = ['GET'])
def checkRoleForAdmin():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    return jsonify({'message': 'Granted.'}), 200

# Moderation
@app.route('/api/user/<int:userID>/ban', methods = ['POST'])
def banUser(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    user = db.select('Users', ['status', 'role'], 'WHERE id = %s', [userID])
    if not user:
        return jsonify({'message': 'User not found.'}), 404 
    user = user[0]
    if user[0] == 'banned':
        return jsonify({'message': 'User is already banned.'}), 401
    if user[1] == 'mod' and role == 'mod':
        return jsonify({'message': 'Cannot ban another moderator as a moderator.'}), 401
    if user[1] == 'admin' and role == 'owner':
        columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
        values = [userAdminID, datetime.now(timezone.utc), 'user', 'ban', reason, userID]
        db.insert('ModerationLogs', columns, values)
        db.update("Users", ["status"], ['banned'], "WHERE id = %s", [userID])
        return jsonify({'message': 'User banned.'}), 200
    if user[1] == 'admin':
        return jsonify({'message': 'User is an administrator.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'user', 'ban', reason, userID]
    db.insert('ModerationLogs', columns, values)
    db.update("Users", ["status"], ['banned'], "WHERE id = %s", [userID])
    return jsonify({'message': 'User banned.'}), 200

@app.route('/api/user/<int:userID>/pardon', methods = ['POST'])
def pardonUser(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    user = db.select('Users', ['status', 'role'], 'WHERE id = %s', [userID])
    if not user:
        return jsonify({'message': 'User not found.'}), 404 
    user = user[0]
    if user[0] != 'banned':
        return jsonify({'message': 'User is already unbanned.'}), 401
    if user[1] == 'mod' and role == 'mod':
        return jsonify({'message': 'Cannot unban another moderator as a moderator.'}), 401
    if user[1] == 'admin' and role == 'owner':
        columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
        values = [userAdminID, datetime.now(timezone.utc), 'user', 'pardon', reason, userID]
        db.insert('ModerationLogs', columns, values)
        db.update("Users", ["status"], ['active'], "WHERE id = %s", [userID])
        return jsonify({'message': 'User unbanned.'}), 200
    if user[1] == 'admin':
        return jsonify({'message': 'User is an administrator.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'user', 'pardon', reason, userID]
    db.insert('ModerationLogs', columns, values)
    db.update("Users", ["status"], ['active'], "WHERE id = %s", [userID])
    return jsonify({'message': 'User unbanned.'}), 200

@app.route('/api/user/<int:userID>/demote', methods = ['POST'])
def demoteUser(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    user = db.select('Users', ['status', 'role'], 'WHERE id = %s', [userID])
    if not user:
        return jsonify({'message': 'User not found.'}), 404 
    user = user[0]
    if user[1] == 'user':
        return jsonify({'message': 'User already has lowest role.'}), 401
    if user[1] == 'mod' and role == 'mod':
        return jsonify({'message': 'Cannot demote another moderator as a moderator.'}), 401
    if user[1] == 'admin' and role == 'owner':
        columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
        values = [userAdminID, datetime.now(timezone.utc), 'user', 'demotion', reason, userID]
        db.insert('ModerationLogs', columns, values)
        db.update("Users", ["role"], ['user'], "WHERE id = %s", [userID])
        return jsonify({'message': 'User demoted.'}), 200
    if user[1] == 'admin':
        return jsonify({'message': 'Cannot demote an administrator without owner role'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'user', 'demotion', reason, userID]
    db.insert('ModerationLogs', columns, values)
    db.update("Users", ["role"], ['user'], "WHERE id = %s", [userID])
    return jsonify({'message': 'User demoted.'}), 200

@app.route('/api/user/<int:userID>/promote', methods = ['POST'])
def promoteUser(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'admin':
        user = db.select('Users', ['status', 'role'], 'WHERE id = %s', [userID])
        if not user:
            return jsonify({'message': 'User not found.'}), 404 
        user = user[0]
        if user[1] == 'admin' or user[1] == 'mod' or user[1] == 'owner':
            return jsonify({'message': 'Insufficient permissions to promote this role.'}), 401
        if user[1] == 'user':
            columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
            values = [userAdminID, datetime.now(timezone.utc), 'user', 'promotion to moderator', reason, userID]
            db.insert('ModerationLogs', columns, values)
            db.update("Users", ["role"], ['mod'], "WHERE id = %s", [userID])
            return jsonify({'message': 'User promoted to moderator.'}), 200
        return jsonify({'message': 'Promotion failed.'}), 401
    if role == 'owner':
        user = db.select('Users', ['status', 'role'], 'WHERE id = %s', [userID])
        if not user:
            return jsonify({'message': 'User not found.'}), 404 
        user = user[0]
        if user[1] == 'user':
            columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
            values = [userAdminID, datetime.now(timezone.utc), 'user', 'promotion to moderator', reason, userID]
            db.insert('ModerationLogs', columns, values)
            db.update("Users", ["role"], ['mod'], "WHERE id = %s", [userID])
            return jsonify({'message': 'User promoted to moderator.'}), 200
        if user[1] == 'mod':
            columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
            values = [userAdminID, datetime.now(timezone.utc), 'user', 'promotion to admin', reason, userID]
            db.insert('ModerationLogs', columns, values)
            db.update("Users", ["role"], ['admin'], "WHERE id = %s", [userID])
            return jsonify({'message': 'Moderator promoted to administrator.'}), 200
        if user[1] == 'admin':
            return jsonify({'message': 'Cannot promote admin to owner through dashboard.'}), 401
    return jsonify({'message': 'Access denied.'}), 403

@app.route('/api/post/<int:postID>/hide', methods = ['POST'])
def hidePost(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    post = db.select('Posts', ['visibility'], 'WHERE id = %s', [postID])
    if not post:
        return jsonify({'message': 'Post not found.'}), 404 
    post = post[0]
    if post[0] == 0:
        return jsonify({'message': 'Cannot hide a hidden post.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'post', 'hide', reason, postID]
    db.insert('ModerationLogs', columns, values)
    db.update("Posts", ["visibility"], [0], "WHERE id = %s", [postID])
    return jsonify({'message': 'Post hidden.'}), 200

@app.route('/api/post/<int:postID>/show', methods = ['POST'])
def showPost(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    post = db.select('Posts', ['visibility'], 'WHERE id = %s', [postID])
    if not post:
        return jsonify({'message': 'Post not found.'}), 404 
    post = post[0]
    if post[0] == 1:
        return jsonify({'message': 'Cannot show a visible post.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'post', 'show', reason, postID]
    db.insert('ModerationLogs', columns, values)
    db.update("Posts", ["visibility"], [1], "WHERE id = %s", [postID])
    return jsonify({'message': 'Post no longer hidden.'}), 200

@app.route('/api/review/<int:reviewID>/hide', methods = ['POST'])
def hideReview(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    review = db.select('Reviews', ['visibility'], 'WHERE id = %s', [reviewID])
    if not review:
        return jsonify({'message': 'Review not found.'}), 404 
    review = review[0]
    if review[0] == 0:
        return jsonify({'message': 'Cannot hide a hidden review.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'review', 'hide', reason, reviewID]
    db.insert('ModerationLogs', columns, values)
    db.update("Reviews", ["visibility"], [0], "WHERE id = %s", [reviewID])
    return jsonify({'message': 'Review hidden.'}), 200

@app.route('/api/review/<int:reviewID>/show', methods = ['POST'])
def showReview(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    review = db.select('Reviews', ['visibility'], 'WHERE id = %s', [reviewID])
    if not review:
        return jsonify({'message': 'Review not found.'}), 404 
    review = review[0]
    if review[0] == 1:
        return jsonify({'message': 'Cannot show a visible review.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'review', 'show', reason, reviewID]
    db.insert('ModerationLogs', columns, values)
    db.update("Reviews", ["visibility"], [1], "WHERE id = %s", [reviewID])
    return jsonify({'message': 'Review no longer hidden.'}), 200

@app.route('/api/comment/<int:commentID>/hide', methods = ['POST'])
def hideComment(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    comment = db.select('Comments', ['visibility'], 'WHERE id = %s', [commentID])
    if not comment:
        return jsonify({'message': 'Comment not found.'}), 404 
    comment = comment[0]
    if comment[0] == 0:
        return jsonify({'message': 'Cannot hide a hidden comment.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'comment', 'hide', reason, commentID]
    db.insert('ModerationLogs', columns, values)
    db.update("Comments", ["visibility"], [0], "WHERE id = %s", [commentID])
    return jsonify({'message': 'Comment hidden.'}), 200

@app.route('/api/comment/<int:commentID>/show', methods = ['POST'])
def showComment(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    reason = data.get('reason')
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    comment = db.select('Comments', ['visibility'], 'WHERE id = %s', [commentID])
    if not comment:
        return jsonify({'message': 'Comment not found.'}), 404 
    comment = comment[0]
    if comment[0] == 1:
        return jsonify({'message': 'Cannot show a visible comment.'}), 401
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    values = [userAdminID, datetime.now(timezone.utc), 'comment', 'show', reason, commentID]
    db.insert('ModerationLogs', columns, values)
    db.update("Comments", ["visibility"], [1], "WHERE id = %s", [commentID])
    return jsonify({'message': 'Comment no longer hidden.'}), 200

# ------------------------------------------
# Hardware
# ------------------------------------------
@app.route('/api/hardware/create', methods=['POST'])
def createHardware():
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403

    # Get post data from user
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    brand = data.get('brand')
    model = data.get('model')
    specs = data.get('specs')
    tp = data.get('type')
    speed = data.get('speed')
    image_url = data.get('image_url')
    
    if not name or len(name) > 20:
        return jsonify({'message': 'The title is missing or is too long.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400
    hardwareCheck = db.select('Hardware', ['id'], 'WHERE name = %s', [name])
    if hardwareCheck != None and hardwareCheck != []:
        return jsonify({'message': 'Hardware name is in use.'}), 400

    # Insert into Database
    columns = ['name', 'description', 'brand', 'model', 'specs', 'type', 'speed', 'image_url']
    values = [name, description, brand, model, specs, tp, speed, image_url]
    db.insert('Hardware', columns, values)
    
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    hardware = db.select('Hardware', ['id'], 'WHERE name = %s AND description = %s AND brand = %s AND model = %s AND specs = %s AND type = %s AND speed = %s', [name, description, brand, model, specs, tp, speed])[0][0]
    values = [userAdminID, datetime.now(timezone.utc), 'hardware', 'create', 'new hardware', hardware]
    db.insert('ModerationLogs', columns, values)
    return jsonify({'message': 'Hardware created!'}), 201

@app.route('/api/hardware/delete/<int:hardwareID>', methods=['DELETE'])
def deleteHardware(hardwareID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if role == 'user' or role == 'mod':
        return jsonify({'message': 'Access denied.'}), 403
    
    # Verify that the user owns the post
    hardware = db.select('Hardware', ['id'], 'WHERE id = %s', [hardwareID])
    if (hardware != None and hardware != []):
        db.delete('Hardware', 'WHERE id = %s', [hardwareID])
        columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
        values = [userAdminID, datetime.now(timezone.utc), 'hardware', 'delete', 'deleted hardware', hardware[0][0]]
        db.insert('ModerationLogs', columns, values)
        return jsonify({'message': 'Hardware deleted.'})
    
    return jsonify({'message': 'Hardware does not exist.'}), 404

# Hardware data retrieval
@app.route('/api/hardware', methods=['GET'])
def getAllHardware():
    # Select all hardware
    hardwareList = db.select('Hardware', ['id', 'name', 'brand', 'type', 'specs', 'image_url'])
    
    if hardwareList != None and hardwareList != []:
        # Convert the hardware list to a disctionary
        newHardware = []
        for item in hardwareList:
            newHardware.append({'id': item[0], 'name': item[1], 'brand': item[2], 'type': item[3], 'specs': item[4], 'image_url': item[5]})
            
        return jsonify(newHardware), 200
    
    return jsonify({'message': 'No hardware found'}), 404

@app.route('/api/hardware/<int:hardwareID>', methods=['GET'])
def getHardwareDetails(hardwareID):
    # Get all details for the specific hardwareID
    hardware = db.select('Hardware', ['*'], 'WHERE id = %s', [hardwareID])
    if hardware != None and hardware != []:
        item = hardware[0]
        return jsonify({'message': 'Hardware found.', 'hardware': [{'id': item[0], 'name': item[1], 'brand': item[2], 'model': item[3], 
                         'specs': item[4], 'type': item[5], 'description': item[6], 'speed': item[7], 'image_url':item[8]
        }]}), 200
    
    return jsonify({'message': 'Hardware not found.', 'hardware': []}), 200

# Get user Token and Name
@app.route('/api/user/getid', methods=['GET'])
def getUserIDViaToken():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
        return jsonify({'message':'User is logged in.', 'userID': userID})
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
@app.route('/api/user/getusername', methods=['GET'])
def getUsernameViaToken():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'username', 'display_name'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID, username, display_name = userRecord[0][0], userRecord[0][1], userRecord[0][2]
        return jsonify({'message':'User is logged in.', 'userID': userID, 'username': username, 'display_name': display_name})
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401


# ------------------------------------------
# Posts
# ------------------------------------------
@app.route('/api/posts/create', methods=['POST'])
def createPost():
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    # Get post data from user
    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    subjectName = data.get('subjectName')
    subjectID = None
    
    if subjectName and subjectName.strip():
        subject = db.select('Subjects', ['id'], 'WHERE name = %s', [subjectName])
        if subject != None and subject != []:
            subjectID = subject[0][0]
        else:
            return jsonify({'message': 'Subject name is provided but was not found.'}), 400

    if not title or len(title) > 20:
        return jsonify({'message': 'The title is missing or is too long.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400

    # Insert into Database
    columns = ['userID', 'title', 'description', 'subjectID', 'visibility', 'creation_date']
    values = [userID, title, description, subjectID, True, datetime.now(timezone.utc)]
    
    db.insert('Posts', columns, values)
    return jsonify({'message': 'Post created!'}), 201

@app.route('/api/posts/edit/<int:postID>', methods=['POST'])
def editPost(postID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    # Get post data from user
    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    subjectName = data.get('subjectName')
    subjectID = None
    
    post = db.select('Posts', ['id'], 'WHERE id = %s AND userID = %s', [postID, userID])
    if post == None or post == []:
        return jsonify({'message': 'Post belonging to you with that postID was not found.'}), 400
    
    if subjectName and subjectName.strip():
        subject = db.select('Subjects', ['id'], 'WHERE name = %s', [subjectName])
        if subject != None and subject != []:
            subjectID = subject[0][0]
        else:
            return jsonify({'message': 'Subject name is provided but was not found.'}), 400

    if not title or len(title) > 20:
        return jsonify({'message': 'The title is missing or is too long.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400

    # Insert into Database
    columns = ['userID', 'title', 'description', 'subjectID', 'visibility', 'update_date']
    values = [userID, title, description, subjectID, True, datetime.now(timezone.utc)]
    
    db.update("Posts", columns, values, "WHERE id = %s AND userID = %s", [postID, userID])
    return jsonify({'message': 'Post created!'}), 201

@app.route('/api/posts/delete/<int:postID>', methods=['DELETE'])
def deletePost(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    # Verify that the user owns the post
    post = db.select('Posts', ['userID'], 'WHERE id = %s AND userID = %s', [postID, userID])
    if (post != None and post != []) and post[0][0] == userID:
        db.delete('Posts', 'WHERE id = %s', [postID])
        return jsonify({'message': 'Post deleted.'})
    
    return jsonify({'message': 'Access denied.'}), 403

@app.route('/api/posts/<int:postID>', methods = ['GET'])
def getPost(postID):
    post = db.select('Posts', ['id', 'userID', 'description', 'title', 'image_url', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE id = %s', [postID])
    if post != None and post != []:
        item = post[0]
        if item[8]:
            name = db.select('Users', ['display_name', 'username'], 'WHERE id = %s', [item[1]])
            name = name[0][0] if (name != None and name != []) else name[0][1]
            subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [item[5]])
            if not subjectName:
                    subjectName = 'None'
            else:
                subjectName = subjectName[0][0]
            return jsonify({'message': 'Post found.', 'posts': [{'id': item[0], 'userID': item[1], 'username': name, 'description': item[2], 'title': item[3], 
                                                                'image_url': item[4], 'subjectID': item[5], 'subjectName': subjectName, 'creation_date': item[6], 'update_date': item[7]}]}), 200
    
    return jsonify({'message': 'Post not found.', 'posts': []}), 200

@app.route('/api/posts/dict/<int:postID>', methods = ['GET'])
def getPostDict(postID):
    post = db.select('Posts', ['id', 'userID', 'description', 'title', 'image_url', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE id = %s', [postID])
    if post != None and post != []:
        item = post[0]
        if item[8]:
            name = db.select('Users', ['display_name', 'username'], 'WHERE id = %s', [item[1]])
            name = name[0][0] if (name != None and name != []) else name[0][1]
            subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [item[5]])
            if not subjectName:
                    subjectName = 'None'
            else:
                subjectName = subjectName[0][0]
            return jsonify({'message': 'Post found.', 'posts': {'id': item[0], 'userID': item[1], 'username': name, 'description': item[2], 'title': item[3], 
                                                                'image_url': item[4], 'subjectID': item[5], 'subjectName': subjectName, 'creation_date': item[6], 'update_date': item[7]}}), 200
    
    return jsonify({'message': 'Post not found.', 'posts': {}}), 200

# ------------------------------------------
# Reviews
# ------------------------------------------
@app.route('/api/reviews/create/<int:hardwareID>', methods=['POST'])
def createReview(hardwareID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    # Get review data from user
    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    rating = float(data.get('rating'))

    if not title or not len(title) < 21:
        return jsonify({'message': 'The title is missing or is too long.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400
    if (rating > 5 or rating < 1):
        return jsonify({'message': 'The review is out of range.'}), 400
    elif (rating % 0.5 != 0):
        return jsonify({'message': 'The review is not in increments of 0.5.'}), 400
    
    checkReviews = db.select('Reviews', ['id'], 'WHERE userID = %s AND hardwareID = %s', [userID, hardwareID])
    if checkReviews != None and checkReviews != []:
        for i in checkReviews:
            db.delete('Reviews', 'WHERE id = %s', [i[0]])
    
    # Insert into Database
    columns = ['userID', 'hardwareID', 'rating', 'description', 'title', 'creation_date', 'update_date', 'visibility']
    values = [userID, hardwareID, rating, description, title, datetime.now(timezone.utc), datetime.now(timezone.utc), True]
    
    db.insert('Reviews', columns, values)
    return jsonify({'message': 'Review created!'}), 201

@app.route('/api/reviews/edit/<int:reviewID>', methods=['POST'])
def editReview(reviewID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    # Get post data from user
    data = request.get_json()
    title = data.get('title')
    description = data.get('description')
    rating = data.get('rating')
    subjectID = None
    
    post = db.select('Reviews', ['id'], 'WHERE id = %s AND userID = %s', [reviewID, userID])
    if post == None or post == []:
        return jsonify({'message': 'Post belonging to you with that postID was not found.'}), 400

    if not title or len(title) > 20:
        return jsonify({'message': 'The title is missing or is too long.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400

    # Insert into Database
    columns = ['title', 'description', 'rating', 'visibility', 'update_date']
    values = [title, description, rating, True, datetime.now(timezone.utc)]
    
    db.update("Reviews", columns, values, "WHERE id = %s AND userID = %s", [reviewID, userID])
    return jsonify({'message': 'Post created!'}), 201

@app.route('/api/reviews/delete/<int:reviewID>', methods=['DELETE'])
def deleteReview(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    # Verify that the user owns the post
    review = db.select('Reviews', ['userID'], 'WHERE id = %s AND userID = %s', [reviewID, userID])
    if (review != None and review != []) and review[0][0] == userID:
        db.delete('Reviews', 'WHERE id = %s', [reviewID])
        return jsonify({'message': 'Review deleted.'})
    
    return jsonify({'message': 'Access denied.'}), 403

@app.route('/api/reviews/<int:reviewID>', methods = ['GET'])
def getReview(reviewID):
    review = db.select('Reviews', ['id', 'userID', 'hardwareID', 'rating', 'description', 'title', 'creation_date', 'update_date', 'visibility'], 'WHERE id = %s', [reviewID])
    if review != None and review != []:
        item = review[0]
        if item[8]:
            return jsonify({'message': 'Review found.', 'reviews':{'id': item[0], 'userID' :item[1], 'hardwareID': item[2], 
                                                               'rating': item[3], 'description': item[4], 'title': item[5], 
                                                               'creation_date': item[6], 'update_date': item[7]}}), 200
    return jsonify({'message': 'Review not found.'}), 404

@app.route('/api/reviews/alt/<int:reviewID>', methods = ['GET'])
def getReviewAlt(reviewID):
    review = db.select('Reviews', ['id', 'userID', 'hardwareID', 'rating', 'description', 'title', 'creation_date', 'update_date', 'visibility'], 'WHERE id = %s', [reviewID])
    if review != None and review != []:
        item = review[0]
        if item[8]:
            return jsonify({'message': 'Review found.', 'reviews':[{'id': item[0], 'userID' :item[1], 'hardwareID': item[2], 
                                                               'rating': item[3], 'description': item[4], 'title': item[5], 
                                                               'creation_date': item[6], 'update_date': item[7]}]}), 200
    return jsonify({'message': 'Review not found.'}), 404

# ------------------------------------------
# Subjects
# ------------------------------------------
@app.route('/api/subjects/create', methods=['POST'])
def createSubject():
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if role == 'user':
        return jsonify({'message': 'Access denied.'}), 403

    # Get post data from user
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    pfp_url = data.get('pfp_url')
    
    if not name or len(name) > 20:
        return jsonify({'message': 'The title is missing or is too long.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400
    subjectCheck = db.select('Subjects', ['id'], 'WHERE name = %s', [name])
    if subjectCheck != None and subjectCheck != []:
        return jsonify({'message': 'Subject name is in use.'}), 400

    # Insert into Database
    columns = ['name', 'description', 'pfp_url', 'creation_date']
    values = [name, description, pfp_url, datetime.now(timezone.utc)]
    db.insert('Subjects', columns, values)
    
    columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
    subject = db.select('Subjects', ['id'], 'WHERE name = %s', [name])[0][0]
    values = [userAdminID, datetime.now(timezone.utc), 'subject', 'create', 'new subject', subject]
    db.insert('ModerationLogs', columns, values)
    return jsonify({'message': 'Subject created!'}), 201

@app.route('/api/subjects/delete/<int:subjectID>', methods=['DELETE'])
def deleteSubject(subjectID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userAdminID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userAdminID = userRecord[0][0]
        role = userRecord[0][1]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if role == 'user' or role == 'mod':
        return jsonify({'message': 'Access denied.'}), 403
    
    # Verify that the user owns the post
    subject = db.select('Subjects', ['id'], 'WHERE id = %s', [subjectID])
    if (subject != None and subject != []):
        db.delete('Subjects', 'WHERE id = %s', [subjectID])
        columns = ['modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID']
        values = [userAdminID, datetime.now(timezone.utc), 'subject', 'delete', 'deleted subject', subject[0][0]]
        db.insert('ModerationLogs', columns, values)
        return jsonify({'message': 'Subject deleted.'})
    
    return jsonify({'message': 'Subject does not exist.'}), 404

@app.route('/api/subjects/<int:subjectID>', methods = ['GET'])
def getSubject(subjectID):
    subject = db.select('Subjects', ['id', 'name', 'description', 'creation_date', 'pfp_url'], 'WHERE id = %s', [subjectID])
    if subject != None and subject != []:
        item = subject[0]
        return jsonify({'message': 'Subject found.', 'subjects':[{'id': item[0], 'name' :item[1], 'description': item[2], 
                                                           'creation_date': item[3], 'pfp_url': item[4]}]}), 200
    
    return jsonify({'message': 'Subject not found.', 'subjects': []}), 200

@app.route('/api/subjects/nametoid/', methods = ['POST'])
def getSubjectID(name):
    data = request.get_json()
    name = data.get('name')
    subject = db.select('Subjects', ['id'], 'WHERE name = %s', [name])
    if subject != None and subject != []:
        item = subject[0]
        return jsonify({'message': 'Subject found.', 'subjectID': item[0]}), 200
    
    return jsonify({'message': 'Subject not found.', 'subjectID': -1}), 404

# ------------------------------------------
# Comments
# ------------------------------------------
@app.route('/api/comments/create/post/<int:postID>', methods=['POST'])
def createPostComment(postID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    post = db.select('Posts', ['id'], 'WHERE id = %s', [postID])
    if not(post != None and post != []):
        return jsonify({'message': 'Post not found.'}), 404

    # Get post data from user
    data = request.get_json()
    description = data.get('description')

    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400

    # Insert into Database
    columns = ['userID', 'postID', 'description', 'creation_date', 'visibility']
    values = [userID, postID, description, datetime.now(timezone.utc), True]
    
    db.insert('Comments', columns, values)
    return jsonify({'message': 'Comment created!'}), 201

@app.route('/api/comments/create/reply/<int:commentID>', methods=['POST'])
def createReplyComment(commentID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    comment = db.select('Comments', ['postID'], 'WHERE id = %s', [commentID])
    if not(comment != None and comment != []):
        return jsonify({'message': 'Comment not found.'}), 404

    postID = comment[0][0]
    # Get post data from user
    data = request.get_json()
    description = data.get('description')

    if len(description) > 250:
        return jsonify({'message': 'The post is too long.'}), 400

    # Insert into Database
    columns = ['userID', 'postID', 'commentID', 'description', 'creation_date', 'visibility']
    values = [userID, postID, commentID, description, datetime.now(timezone.utc), True]
    
    db.insert('Comments', columns, values)
    return jsonify({'message': 'Reply created!'}), 201

@app.route('/api/comments/edit/<int:reviewID>', methods=['POST'])
def editComment(reviewID):
    # Get token
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    author = ''
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    # Get post data from user
    data = request.get_json()
    description = data.get('description')
    
    post = db.select('Comments', ['id'], 'WHERE id = %s AND userID = %s', [reviewID, userID])
    if post == None or post == []:
        return jsonify({'message': 'Comment belonging to you with that commentID was not found.'}), 400

    if not description:
        return jsonify({'message': 'No description was provided.'}), 400
    if len(description) > 250:
        return jsonify({'message': 'The comment is too long.'}), 400

    # Insert into Database
    columns = ['description', 'visibility', 'update_date']
    values = [description, True, datetime.now(timezone.utc)]
    
    db.update("Comments", columns, values, "WHERE id = %s AND userID = %s", [reviewID, userID])
    return jsonify({'message': 'Comment edited!'}), 201

@app.route('/api/comments/delete/<int:commentID>', methods=['DELETE'])
def deleteComment(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    # Verify that the user owns the post
    comment = db.select('Comments', ['userID'], 'WHERE id = %s AND userID = %s', [commentID, userID])
    if (comment != None and comment != []) and comment[0][0] == userID:
        db.delete('Comments', 'WHERE id = %s AND userID = %s', [commentID, userID])
        return jsonify({'message': 'Comment deleted.'})
    return jsonify({'message': 'Access denied.'}), 403

@app.route('/api/comments/<int:commentID>', methods = ['GET'])
def getComment(commentID):
    comment = db.select('Comments', ['id', 'userID', 'postID', 'commentID', 'description', 'creation_date', 'update_date', 'image_url', 'visibility'], 'WHERE id = %s', [commentID])
    if comment != None and comment != []:
        item = comment[0]
        if item[8]:
            return jsonify({'message': 'Comment not found.', 'comment': {'id': item[0], 'userID' :item[1], 'postID': item[2], 'commentID': item[3], 'description': item[4], 'creation_date': item[5], 'update_date': item[6], 'image_url': item[7]}}), 200
    return jsonify({'message': 'Comment not found.', 'comment': {}}), 404

@app.route('/api/comments/arr/<int:commentID>', methods = ['GET'])
def getCommentAlternate(commentID):
    comment = db.select('Comments', ['id', 'userID', 'postID', 'commentID', 'description', 'creation_date', 'update_date', 'image_url', 'visibility'], 'WHERE id = %s', [commentID])
    if comment != None and comment != []:
        item = comment[0]
        if item[8]:
            name = db.select('Users', ['display_name', 'username'], 'WHERE id = %s', [item[1]])
            name = name[0][0] if (name != None and name != []) else name[0][1]
            return jsonify({'message': 'Comment not found.', 'comment': [{'id': item[0], 'userID' :item[1], 'postID': item[2], 'username': name, 'commentID': item[3], 
                                                                          'description': item[4], 'creation_date': item[5], 'update_date': item[6], 'image_url': item[7]}]}), 200
    return jsonify({'message': 'Comment not found.', 'comment': []}), 200

@app.route('/api/comments/post/<int:postID>', methods = ['GET'])
def getPostComments(postID):
    post = db.select('Posts', ['id'], 'WHERE id = %s', [postID])
    if not(post != None and post != []):
        return jsonify({'message': 'Post not found.'}), 404
    comments = db.select('Comments', ['id', 'userID', 'postID', 'commentID', 'description', 'creation_date', 'update_date', 'image_url', 'visibility'], 'WHERE postID = %s', [postID])
    if comments != None and comments != []:
        postComments = []
        for i in comments:
            item = i
            if item[8] and not item[3]:
                name = db.select('Users', ['display_name', 'username'], 'WHERE id = %s', [item[1]])
                name = name[0][0] if (name != None and name != []) else name[0][1]
                postComments.append({'id': item[0], 'userID' :item[1], 'username': name, 'postID': item[2], 'commentID': item[3], 'description': item[4], 
                                       'creation_date': item[5], 'update_date': item[6], 'image_url': item[7]})
        return jsonify({'message': 'Comments found.', 'comments': postComments}), 200
    return jsonify({'message': 'Comments not found.', 'comments': []}), 200

@app.route('/api/comments/comment/<int:commentID>', methods = ['GET'])
def getReplyComments(commentID):
    comments = db.select('Comments', ['id', 'userID', 'postID', 'commentID', 'description', 'creation_date', 'update_date', 'image_url', 'visibility'], 
                         'WHERE commentID = %s', [commentID])
    if comments != None and comments != []:
        postComments = []
        for i in comments:
            item = i
            if item[8]:
                name = db.select('Users', ['display_name', 'username'], 'WHERE id = %s', [item[1]])
                name = name[0][0] if (name != None and name != []) else name[0][1]
                postComments.append({'id': item[0], 'userID' :item[1], 'username': name, 'postID': item[2], 'commentID': item[3], 'description': item[4], 
                                       'creation_date': item[5], 'update_date': item[6], 'image_url': item[7]})
        return jsonify({'message': 'Comments found.', 'comments': postComments}), 200
    return jsonify({'message': 'Comments not found.', 'comments': []}), 200

@app.route('/api/comments/comment/<int:commentID>/count', methods = ['GET'])
def getReplyCommentsCount(commentID):
    comments = db.select('Comments', ['id', 'userID', 'postID', 'commentID', 'description', 'creation_date', 'update_date', 'image_url', 'visibility'], 
                         'WHERE commentID = %s', [commentID])
    if comments != None and comments != []:
        postComments = []
        for i in comments:
            item = i
            if item[8]:
                name = db.select('Users', ['display_name', 'username'], 'WHERE id = %s', [item[1]])
                name = name[0][0] if (name != None and name != []) else name[0][1]
                postComments.append({'id': item[0], 'userID' :item[1], 'username': name, 'postID': item[2], 'commentID': item[3], 'description': item[4], 
                                       'creation_date': item[5], 'update_date': item[6], 'image_url': item[7]})
        return jsonify({'message': 'Comments found.', 'commentCount': len(postComments)}), 200
    return jsonify({'message': 'Comments not found.', 'commentCount': 0}), 200

@app.route('/api/comments/post/comment/<int:postID>/count', methods = ['GET'])
def getReplyCommentsCountForEachOnPost(postID):
    post = db.select('Posts', ['id'], 'WHERE id = %s', [postID])
    if not(post != None and post != []):
        return jsonify({'message': 'Post not found.'}), 404
    comments = db.select('Comments', ['id', 'commentID', 'visibility'], 'WHERE postID = %s AND commentID IS NOT NULL', [postID])
    if not (comments != None and comments != []):
        return jsonify({'message': 'Comments not found.', 'commentCount': {}}), 200

    countPerComment = {}
    for i in comments:
        commentID = i[1]
        if commentID not in countPerComment:
            total = len(db.select('Comments', ['id'], 'WHERE commentID = %s', [commentID]))
            countPerComment[commentID] = total
                
    return jsonify({'message': 'Comments found.', 'commentCount': countPerComment}), 200

# ------------------------------------------
# Likes
# ------------------------------------------
@app.route('/api/posts/like/<int:postID>', methods = ['POST'])
def likePost(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    postToLike = db.select('Posts', ['*'], 'WHERE id = %s', [postID])
    if postToLike != None and postToLike != []:
        checkLike = db.select('PostLikes', ['*'], 'WHERE postID = %s AND userID = %s', [postID, userID])
        likeExists = (checkLike != None and checkLike != [])
        if likeExists:
            return jsonify({'message': 'You have already liked this post.'}), 400
        else:
            columns = ['postID', 'userID']
            values = [postID, userID]
            db.insert('PostLikes', columns, values)
            return jsonify({'message': f'Successfully liked post {postID}.'}), 201
    return jsonify({'message': 'No post found.'}), 404

@app.route('/api/posts/unlike/<int:postID>', methods = ['DELETE'])
def unlikePost(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    postToUnlike = db.select('Posts', ['*'], 'WHERE id = %s', [postID])
    if postToUnlike != None and postToUnlike != []:
        checkLike = db.select('PostLikes', ['*'], 'WHERE postID = %s AND userID = %s', [postID, userID])
        likeExists = (checkLike != None and checkLike != [])
        if likeExists:
            values = [postID, userID]
            db.delete('PostLikes', 'WHERE postID = %s AND userID = %s', values)
            return jsonify({'message': f'Successfully unliked post {postID}.'}), 200
        else:
            return jsonify({'message': 'This post is not liked by you currently.'}), 400
    return jsonify({'message': 'No post found.'}), 404

@app.route('/api/reviews/like/<int:reviewID>', methods = ['POST'])
def likeReview(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    reviewToLike = db.select('Reviews', ['*'], 'WHERE id = %s', [reviewID])
    if reviewToLike != None and reviewToLike != []:
        checkLike = db.select('ReviewLikes', ['*'], 'WHERE reviewID = %s AND userID = %s', [reviewID, userID])
        likeExists = (checkLike != None and checkLike != [])
        if likeExists:
            return jsonify({'message': 'You have already liked this review.'}), 400
        else:
            columns = ['reviewID', 'userID']
            values = [reviewID, userID]
            db.insert('ReviewLikes', columns, values)
            return jsonify({'message': f'Successfully liked review {reviewID}.'}), 201
    return jsonify({'message': 'No review found.'}), 404

@app.route('/api/reviews/unlike/<int:reviewID>', methods = ['DELETE'])
def unlikeReview(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    reviewToLike = db.select('Reviews', ['*'], 'WHERE id = %s', [reviewID])
    if reviewToLike != None and reviewToLike != []:
        checkLike = db.select('ReviewLikes', ['*'], 'WHERE reviewID = %s AND userID = %s', [reviewID, userID])
        likeExists = (checkLike != None and checkLike != [])
        if likeExists:
            values = [reviewID, userID]
            db.delete('ReviewLikes', 'WHERE reviewID = %s AND userID = %s', values)
            return jsonify({'message': f'Successfully unliked review {reviewID}.'}), 200
        else:
            return jsonify({'message': 'This review is not liked by you currently.'}), 400
    return jsonify({'message': 'No review found.'}), 404

@app.route('/api/comments/like/<int:commentID>', methods = ['POST'])
def likeComment(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    commentToLike = db.select('Comments', ['*'], 'WHERE id = %s', [commentID])
    if commentToLike != None and commentToLike != []:
        checkLike = db.select('CommentLikes', ['*'], 'WHERE commentID = %s AND userID = %s', [commentID, userID])
        likeExists = (checkLike != None and checkLike != [])
        if likeExists:
            return jsonify({'message': 'You have already liked this comment.'}), 400
        else:
            columns = ['commentID', 'userID']
            values = [commentID, userID]
            db.insert('CommentLikes', columns, values)
            return jsonify({'message': f'Successfully liked comment {commentID}.'}), 201
    return jsonify({'message': 'No comment found.'}), 404

@app.route('/api/comments/unlike/<int:commentID>', methods = ['DELETE'])
def unlikeComment(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    commentToLike = db.select('Comments', ['*'], 'WHERE id = %s', [commentID])
    if commentToLike != None and commentToLike != []:
        checkLike = db.select('CommentLikes', ['*'], 'WHERE commentID = %s AND userID = %s', [commentID, userID])
        likeExists = (checkLike != None and checkLike != [])
        if likeExists:
            values = [commentID, userID]
            db.delete('CommentLikes', 'WHERE commentID = %s AND userID = %s', values)
            return jsonify({'message': f'Successfully unliked comment {commentID}.'}), 200
        else:
            return jsonify({'message': 'This comment is not liked by you currently.'}), 400
    return jsonify({'message': 'No comment found.'}), 404

# Like Counts For Media
@app.route('/api/posts/likes/count/<int:postID>', methods = ['GET'])
def postLikeCount(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    post = db.select('Posts', ['*'], 'WHERE id = %s', [postID])
    if post != None and post != []:
        postLikes = db.select('PostLikes', ['postID', 'userID'], 'WHERE postID = %s', [postID])
        likeCount = 0
        if postLikes != None and postLikes != []:
            likeCount = len(postLikes)
        return jsonify({'message': 'Post found.', 'likes': likeCount}), 200
    return jsonify({'message': 'No post found.', 'likes': 0}), 200

@app.route('/api/reviews/likes/count/<int:reviewID>', methods = ['GET'])
def reviewLikeCount(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    review = db.select('Reviews', ['*'], 'WHERE id = %s', [reviewID])
    if review != None and review != []:
        reviewLikes = db.select('ReviewLikes', ['reviewID', 'userID'], 'WHERE reviewID = %s', [reviewID])
        likeCount = 0
        if reviewLikes != None and reviewLikes != []:
            likeCount = len(reviewLikes)
        return jsonify({'message': 'Review found.', 'likes': likeCount}), 200
    return jsonify({'message': 'No review found.', 'likes': 0}), 200

@app.route('/api/comments/likes/count/<int:commentID>', methods = ['GET'])
def commentLikeCount(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    comment = db.select('Comments', ['*'], 'WHERE id = %s', [commentID])
    if comment != None and comment != []:
        commentLikes = db.select('CommentLikes', ['commentID', 'userID'], 'WHERE commentID = %s', [commentID])
        likeCount = 0
        if commentLikes != None and commentLikes != []:
            likeCount = len(commentLikes)
        return jsonify({'message': 'Comment found.', 'likes': likeCount}), 200
    return jsonify({'message': 'No comment found.', 'likes': 0}), 200

# User Likes
@app.route('/api/profile/likes/posts/<int:userID>', methods = ['GET'])
def likedPosts(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    postLikes = db.select('PostLikes', ['postID'], 'WHERE userID = %s', [userID])
    if postLikes != None and postLikes != []:
        posts = []
        for i in postLikes:
            post = db.select('Posts', ['id', 'userID', 'description', 'title', 'image_url', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE id = %s', [i[0]])
            if post and post[0][8]:
                posts.append({'id': post[0][0], 'userID': post[0][1], 'description': post[0][2], 'title': post[0][3], 'image_url': post[0][4], 
                              'subjectID': post[0][5], 'creation_date': post[0][6], 'update_date': post[0][7]}), 200
        return jsonify({'message': 'Posts found.', 'posts': posts}), 200
    return jsonify({'message': 'No posts found.', 'posts': []}), 200

@app.route('/api/liked/posts/<int:postID>', methods = ['GET'])
def checkIfPostLiked(postID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    postLikes = db.select('PostLikes', ['postID'], 'WHERE userID = %s AND postID = %s', [userID, postID])
    if postLikes != None and postLikes != []:
        return jsonify({'message': 'Like found.', 'like': True}), 200
    return jsonify({'message': 'No like found.', 'like': False}), 200

@app.route('/api/liked/comments/<int:commentID>', methods = ['GET'])
def checkIfCommentLiked(commentID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    commentLikes = db.select('CommentLikes', ['commentID'], 'WHERE userID = %s AND commentID = %s', [userID, commentID])
    if commentLikes != None and commentLikes != []:
        return jsonify({'message': 'Like found.', 'like': True}), 200
    return jsonify({'message': 'No like found.', 'like': False}), 200

@app.route('/api/liked/reviews/<int:reviewID>', methods = ['GET'])
def checkIfReviewLiked(reviewID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    reviewLikes = db.select('ReviewLikes', ['reviewID'], 'WHERE userID = %s AND reviewID = %s', [userID, reviewID])
    if reviewLikes != None and reviewLikes != []:
        return jsonify({'message': 'Like found.', 'like': True}), 200
    return jsonify({'message': 'No like found.', 'like': False}), 200

@app.route('/api/profile/likes/reviews/<int:userID>', methods = ['GET'])
def likedReviews(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    reviewLikes = db.select('ReviewLikes', ['reviewID'], 'WHERE userID = %s', [userID])
    if reviewLikes != None and reviewLikes != []:
        reviews = []
        for i in reviewLikes:
            review = db.select('Reviews', ['id', 'userID', 'hardwareID', 'rating', 'description', 'title', 'creation_date', 'update_date', 'visibility'], 'WHERE id = %s', [i[0]])
            if review  and review [0][8]:
                reviews.append(review [0])
        return jsonify({'reviews': reviews}), 200
    return jsonify({'message': 'No reviews found.'}), 404

@app.route('/api/profile/likes/posts/<int:userID>', methods = ['GET'])
def likedComments(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    commentLikes = db.select('CommentLikes', ['commentID'], 'WHERE userID = %s', [userID])
    if commentLikes != None and commentLikes != []:
        comments = []
        for i in commentLikes:
            comment = db.select('Comments', ['id', 'userID', 'postID', 'commentID', 'description', 'creation_date', 'update_date', 'image_url', 'visibility'], 'WHERE id = %s', [i[0]])
            if comment and comment[0][8]:
                comments.append(comment[0])
        return jsonify({'comments': comments}), 200
    return jsonify({'message': 'No comments found.'}), 404
    
# ------------------------------------------
# Following
# ------------------------------------------
@app.route('/api/profile/check/following/<int:userIDFollows>', methods = ['GET'])
def checkIfFollowing(userIDFollows):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if userID == userIDFollows:
        return jsonify({'message': 'You cannot follow yourself.', 'followPossible': False, 'following': False}), 200
    follow = db.select('UserFollows', ['userIDFollower', 'userIDFollows'], 'WHERE userIDFollower = %s AND userIDFollows = %s', [userID, userIDFollows])
    following = (follow != None and follow != [])
    return jsonify({'message': 'Check complete.', 'followPossible': True, 'following': following}), 200


@app.route('/api/profile/follow/<int:userIDFollow>', methods = ['POST'])
def followUser(userIDFollow):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    if userID == userIDFollow:
        return jsonify({'message': 'You cannot follow yourself.'}), 400
    userToFollow = db.select('Users', ['*'], 'WHERE id = %s', [userIDFollow])
    if userToFollow != None and userToFollow != []:
        checkFollow = db.select('UserFollows', ['*'], 'WHERE userIDFollower = %s AND userIDFollows = %s', [userID, userIDFollow])
        followExists = (checkFollow != None and checkFollow != [])
        if followExists:
            return jsonify({'message': 'You are already following this user.'}), 400
        else:
            columns = ['userIDFollower', 'userIDFollows']
            values = [userID, userIDFollow]
            db.insert('UserFollows', columns, values)
            return jsonify({'message': f'Successfully followed user {userIDFollow}.'}), 201
    return jsonify({'message': 'No user found.'}), 404

@app.route('/api/profile/unfollow/<int:userIDFollow>', methods = ['DELETE'])
def unfollowUser(userIDFollow):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    if userID == userIDFollow:
        return jsonify({'message': 'You cannot unfollow yourself.'}), 400
    userToFollow = db.select('Users', ['*'], 'WHERE id = %s', [userIDFollow])
    if userToFollow != None and userToFollow != []:
        checkFollow = db.select('UserFollows', ['*'], 'WHERE userIDFollower = %s AND userIDFollows = %s', [userID, userIDFollow])
        followExists = (checkFollow != None and checkFollow != [])
        if followExists:
            values = [userID, userIDFollow]
            db.delete('UserFollows', 'WHERE userIDFollower = %s AND userIDFollows = %s', values)
            return jsonify({'message': f'Successfully unfollowed user {userIDFollow}.'}), 200
        else:
            return jsonify({'message': 'You are already not following this user.'}), 400
    return jsonify({'message': 'No user found.'}), 404

@app.route('/api/profile/following/subjects/<int:userID>', methods = ['GET'])
def subjectsFollowedByUser(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    follows = db.select('SubjectFollows', ['userID', 'subjectID'], 'WHERE userID = %s', [userID])
    
    if follows != None and follows != []:
        subjectNames = []
        for i in follows:
            name = db.select('Subjects', ['name'], 'WHERE id = %s', [i[1]])
            if name:
                subjectNames.append(name[0][0])
        return jsonify({'names': subjectNames}), 200
    return jsonify({'message': 'No follows found.'}), 404

@app.route('/api/profile/following/<int:userID>', methods = ['GET'])
def userFollowing(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    follows = db.select('UserFollows', ['userIDFollows'], 'WHERE userIDFollower = %s', [userID])
    if follows != None and follows != []:
        userFollowNames = []
        for i in follows:
            user = db.select('Users', ['id', 'username', 'display_name', 'status'], 'WHERE id = %s', [i[0]])
            if user:
                if user[0][3] != 'banned':
                    if user[0][2]:
                        userFollowNames.append({'id': user[0][0], 'username': user[0][1], 'display_name': user[0][2]})
                    else:
                        userFollowNames.append({'id': user[0][0], 'username': user[0][1], 'display_name': user[0][1]})
        return jsonify({'message': 'Follows found.', 'users': userFollowNames}), 200
    return jsonify({'message': 'No follows found.', 'users': []}), 200

@app.route('/api/profile/followers/<int:userID>', methods = ['GET'])
def userFollowers(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    following = db.select('UserFollows', ['userIDFollower'], 'WHERE userIDFollows = %s', [userID])
    if following != None and following != []:
        userFollowNames = []
        for i in following:
            user = db.select('Users', ['id', 'username', 'display_name', 'status'], 'WHERE id = %s', [i[0]])
            if user:
                if user[0][3] != 'banned':
                    if user[0][2]:
                        userFollowNames.append({'id': user[0][0], 'username': user[0][1], 'display_name': user[0][2]})
                    else:
                        userFollowNames.append({'id': user[0][0], 'username': user[0][1], 'display_name': user[0][1]})
        return jsonify({'message': 'Followers found.', 'users': userFollowNames}), 200
    return jsonify({'message': 'No followers found.', 'users': []}), 200

@app.route('/api/subject/follow/<int:subjectID>', methods = ['POST'])
def followSubject(subjectID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    subjectToFollow = db.select('Subjects', ['*'], 'WHERE id = %s', [subjectID])
    if subjectToFollow != None and subjectToFollow != []:
        checkFollow = db.select('SubjectFollows', ['*'], 'WHERE userID = %s AND subjectID = %s', [userID, subjectID])
        followExists = (checkFollow != None and checkFollow != [])
        if followExists:
            return jsonify({'message': 'You are already following this subject.'}), 400
        else:
            columns = ['userID', 'subjectID']
            values = [userID, subjectID]
            db.insert('SubjectFollows', columns, values)
            return jsonify({'message': f'Successfully followed subject {subjectID}.'}), 201
    return jsonify({'message': 'No subject found.'}), 404

@app.route('/api/subject/unfollow/<int:subjectID>', methods = ['DELETE'])
def unfollowSubject(subjectID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    subjectToFollow = db.select('Subjects', ['*'], 'WHERE id = %s', [subjectID])
    if subjectToFollow != None and subjectToFollow != []:
        checkFollow = db.select('SubjectFollows', ['*'], 'WHERE userID = %s AND subjectID = %s', [userID, subjectID])
        followExists = (checkFollow != None and checkFollow != [])
        if followExists:
            values = [userID, subjectID]
            db.delete('SubjectFollows', 'WHERE userID = %s AND subjectID = %s', values)
            return jsonify({'message': f'Successfully unfollowed subject {subjectID}.'}), 200
        else:
            return jsonify({'message': 'You are not following this subject.'}), 400
    return jsonify({'message': 'No subject found.'}), 404

@app.route('/api/subject/check/following/<int:subjectID>', methods = ['GET'])
def checkIfFollowingSubject(subjectID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    follow = db.select('SubjectFollows', ['userID', 'subjectID'], 'WHERE userID = %s AND subjectID = %s', [userID, subjectID])
    following = (follow != None and follow != [])
    return jsonify({'message': 'Check complete.', 'followPossible': True, 'following': following}), 200

# ------------------------------------------        
# Feed
# ------------------------------------------
@app.route('/api/feed/', methods = ['GET'])
def basicFeed(): # Legacy feed
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    userPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE userID = %s ORDER BY creation_date DESC', [userID])
    if userPosts != None and userPosts != []:
        userPostsArray = []
        for i in userPosts:
            if i[8]: # visibility check
                username = db.select('Users', ['display_name'], 'WHERE id = %s', [i[1]])
                if not username:
                    username = db.select('Users', ['username'], 'WHERE id = %s', [i[1]])[0][0]
                else:
                    username = username[0][0]
                subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [i[5]])
                if not subjectName:
                    subjectName = 'None'
                else:
                    subjectName = subjectName[0][0]
                userPostsArray.append({'id': i[0], 'userID': i[1], 'username': username, 'title': i[2], 'image_url': i[3], 'description': i[4], 'subjectID': i[5], 'subjectName': subjectName, 
                                       'creation_date': i[6], 'update_date': i[7]
                                    })
        return jsonify({'message': 'Posts found.', 'posts': userPostsArray}), 200
    else:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200

@app.route('/api/home/feed', methods = ['POST'])
def postDelivery():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    data = request.get_json()
    sortingMethod = data.get('method')
    if not sortingMethod:
        return jsonify({'message': 'Sorting method not provided.'}), 401
    userPosts = []
    if sortingMethod == 'recent':
        userPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'ORDER BY creation_date DESC LIMIT 50', [userID])
    elif sortingMethod == 'subjects':
        subjectsFollowed = db.select('SubjectFollows', ['subjectID'], 'WHERE userID = %s', [userID])
        if subjectsFollowed == None or subjectsFollowed == []:
            return jsonify({'message': 'No posts found.', 'posts': []}), 200
        subjectIDs = []
        for i in subjectsFollowed:
            subjectIDs.append(i[0])
        placeholders = ', '.join(['%s'] * len(subjectIDs))
        query = f'WHERE subjectID in ({placeholders}) ORDER BY creation_date DESC LIMIT 50'
        userPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], query, subjectIDs)
    elif sortingMethod == 'users':
        usersFollowed = db.select('UserFollows', ['userIDFollows'], 'WHERE userIDFollower = %s', [userID])
        if usersFollowed == None or usersFollowed == []:
            return jsonify({'message': 'No posts found.', 'posts': []}), 200
        usersFollowedIDs = []
        for i in usersFollowed:
            usersFollowedIDs.append(i[0])
        placeholders = ', '.join(['%s'] * len(usersFollowedIDs))
        query = f'WHERE userID in ({placeholders}) ORDER BY creation_date DESC LIMIT 50'
        userPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], query, usersFollowedIDs)
    elif sortingMethod == 'popularity':
        oneDayAgo = datetime.now(timezone.utc) - timedelta(days=1)
        postsToCount = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE creation_date >= %s ORDER BY creation_date DESC', [oneDayAgo])
        if postsToCount == None or postsToCount == []:
            return jsonify({'message': 'No posts found.', 'posts': []}), 200
        postIDs = []
        for i in postsToCount:
            postIDs.append(i[0])
        placeholders = ', '.join(['%s'] * len(postIDs))
        query = f'WHERE postID IN ({placeholders}) GROUP BY postID ORDER BY myCount DESC, postID DESC LIMIT 50'
        postLikes = db.select('PostLikes', ['postID', 'COUNT(userID) as myCount'], query, postIDs)
        if postLikes == None or postLikes == []:
            return jsonify({'message': 'Error with like counting.', 'posts': []}), 200
        for item in postLikes:
            for post in postsToCount:
                if post[0] == item[0]:
                    userPosts.append(post)
                    break
    else:
        return jsonify({'message': 'Improper sorting method provided.'}), 401
    
    if userPosts != None and userPosts != []:
        userPostsArray = []
        for i in userPosts:
            if i[8]: # visibility check
                username = db.select('Users', ['display_name'], 'WHERE id = %s', [i[1]])
                if not username:
                    username = db.select('Users', ['username'], 'WHERE id = %s', [i[1]])[0][0]
                else:
                    username = username[0][0]
                subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [i[5]])
                if not subjectName:
                    subjectName = 'None'
                else:
                    subjectName = subjectName[0][0]
                userPostsArray.append({'id': i[0], 'userID': i[1], 'username': username, 'title': i[2], 'image_url': i[3], 'description': i[4], 'subjectID': i[5], 'subjectName': subjectName, 
                                       'creation_date': i[6], 'update_date': i[7]
                                    })
        return jsonify({'message': 'Posts found.', 'posts': userPostsArray}), 200
    else:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200

@app.route('/api/feed/reviews/<int:hardwareID>', methods = ['GET'])
def fetchReviews(hardwareID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    hardwareReviews = db.select('Reviews', ['id', 'userID', 'hardwareID', 'rating', 'description', 'title', 'creation_date', 'update_date', 'visibility'], 'WHERE hardwareID = %s ORDER BY creation_date DESC', [hardwareID])
    if hardwareReviews != None and hardwareReviews != []:
        reviewsArray = []
        for i in hardwareReviews:
            if i[8]: # visibility check
                username = db.select('Users', ['display_name'], 'WHERE id = %s', [i[1]])
                if not username:
                    username = db.select('Users', ['username'], 'WHERE id = %s', [i[1]])[0][0]
                else:
                    username = username[0][0]
                reviewsArray.append({'id': i[0], 'userID': i[1], 'username': username, 'hardwareID': i[2], 'rating': i[3], 'description': i[4], 'title': i[5], 
                                       'creation_date': i[6], 'update_date': i[7]
                                    })
        return jsonify({'message': 'Posts found.', 'posts': reviewsArray}), 200
    else:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200
    
@app.route('/api/user/<int:userID>/profile/posts/liked', methods = ['GET'])
def basicUserLikedFeed(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401

    postsLiked = db.select('PostLikes', ['postID'], 'WHERE userID = %s', [userID])
    if postsLiked == None or postsLiked == []:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200
    postIDs = []
    for i in postsLiked:
        postIDs.append(i[0])
    placeholders = ', '.join(['%s'] * len(postIDs))
    query = f'WHERE id in ({placeholders}) ORDER BY creation_date DESC LIMIT 50'
    userPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], query, postIDs)
    
    if userPosts != None and userPosts != []:
        userPostsArray = []
        for i in userPosts:
            if i[8]: # visibility check
                username = db.select('Users', ['display_name'], 'WHERE id = %s', [i[1]])
                if not username:
                    username = db.select('Users', ['username'], 'WHERE id = %s', [i[1]])[0][0]
                else:
                    username = username[0][0]
                subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [i[5]])
                if not subjectName:
                    subjectName = 'None'
                else:
                    subjectName = subjectName[0][0]
                userPostsArray.append({'id': i[0], 'userID': i[1], 'username': username, 'title': i[2], 'image_url': i[3], 'description': i[4], 'subjectID': i[5], 'subjectName': subjectName, 
                                       'creation_date': i[6], 'update_date': i[7]
                                    })
        return jsonify({'message': 'Posts found.', 'posts': userPostsArray}), 200
    else:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200
    

@app.route('/api/user/<int:userID>/profile/posts', methods = ['GET'])
def basicUserFeed(userID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    userPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE userID = %s ORDER BY creation_date DESC', [userID])
    if userPosts != None and userPosts != []:
        userPostsArray = []
        for i in userPosts:
            if i[8]: # visibility check
                username = db.select('Users', ['display_name'], 'WHERE id = %s', [i[1]])
                if not username:
                    username = db.select('Users', ['username'], 'WHERE id = %s', [i[1]])[0][0]
                else:
                    username = username[0][0]
                subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [i[5]])
                if not subjectName:
                        subjectName = 'None'
                else:
                    subjectName = subjectName[0][0]
                userPostsArray.append({'id': i[0], 'userID': i[1], 'username': username, 'title': i[2], 'image_url': i[3], 'description': i[4], 'subjectID': i[5], 'subjectName': subjectName, 
                                       'creation_date': i[6], 'update_date': i[7]
                                    })
        return jsonify({'message': 'Posts found.', 'posts': userPostsArray}), 200
    else:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200

@app.route('/api/subject/<int:subjectID>/posts', methods = ['GET'])
def basicSubjectFeed(subjectID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    subjectPosts = db.select('Posts', ['id', 'userID', 'title', 'image_url', 'description', 'subjectID', 'creation_date', 'update_date', 'visibility'], 'WHERE subjectID = %s ORDER BY creation_date DESC', [subjectID])
    if subjectPosts != None and subjectPosts != []:
        subjectPostsArray = []
        for i in subjectPosts:
            if i[8]: # visibility check
                username = db.select('Users', ['username'], 'WHERE id = %s', [i[1]])
                if not username:
                    continue
                username = username[0][0]
                subjectName = db.select('Subjects', ['name'], 'WHERE id = %s', [i[5]])
                if not subjectName:
                        subjectName = 'None'
                else:
                    subjectName = subjectName[0][0]
                subjectPostsArray.append({'id': i[0], 'userID': i[1], 'username': username, 'title': i[2], 'image_url': i[3], 'description': i[4], 'subjectID': i[5], 'subjectName': subjectName, 
                                       'creation_date': i[6], 'update_date': i[7]
                                    })
        return jsonify({'message': 'Posts found.', 'posts': subjectPostsArray}), 200
    else:
        return jsonify({'message': 'No posts found.', 'posts': []}), 200

# ------------------------------------------
# AI Review Summaries and Chatbot
# ------------------------------------------
@app.route('/api/bree', methods = ['POST'])
def askBree():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    name = db.select('Users', ['display_name'], 'WHERE id = %s', [userID])[0][0]
    if not(name != None or name != []):
        name = db.select('Users', ['username'], 'WHERE id = %s', [userID])[0][0]
    data = request.get_json()
    prompt = data.get('prompt')
    return jsonify({'message': g.ask(f'The user asking this question is {name}: ' + prompt)}), 200

@app.route('/api/reviews/hardware/<int:hardwareID>/summarize', methods = ['GET'])
def summarizeReview(hardwareID):
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    hardware = db.select('Hardware', ['brand', 'name', 'type', 'description'], 'WHERE id = %s', [hardwareID])
    if hardware != None and hardware != []:
        hardware = hardware[0]
        reviews = db.select('Reviews', ['rating'], 'WHERE hardwareID = %s', [hardwareID])
        if reviews != None and reviews != []:
            avg = 0
            for i in reviews:
                avg += i[0]
            avg = avg / len(reviews)
            avg = round(avg, 1)
            prompt = f'{hardware[0]} {hardware[1]} {hardware[2]} ({avg}/5.0 Stars) - {hardware[3]}'
            return jsonify({'message': g.summarizeReview(prompt), 'rating': avg}), 200
        else:
            return jsonify({'message': 'Failed to access either review.', 'rating': 0}), 200
    return jsonify({'message': 'Failed to access either hardware.', 'rating': 0}), 200

# ------------------------------------------
# Search
# ------------------------------------------
@app.route('/api/search', methods = ['POST'])
def search():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userActiveID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userActiveID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    
    data = request.get_json()
    searchType = data.get('searchType')
    searchQuery = data.get('searchQuery')
    if not searchQuery:
         return jsonify({'message': 'No search query entered.'}), 400
    searchQuery = f'%{searchQuery}%'
    if searchType == 'users':
        users = db.select('Users', ['id', 'username', 'display_name', 'status', 'pfp_url'], 'WHERE username LIKE %s OR display_name LIKE %s', [searchQuery, searchQuery])
        if (users != None and users != []):
            usersArray = []
            for i in users:
                if i[3] == 'banned':
                    continue
                if i[2]:
                    username = f'{i[2]} (@{i[1]})'
                else:
                    username = f'@{i[1]}'
                usersArray.append({'id': i[0], 'username': username, 'pfp_url': i[4]})
            return jsonify({'message': 'Users found.', 'users': usersArray}), 200
        return jsonify({'message': 'Nothing found.', 'users': []}), 200
    elif searchType == 'hardware':
        hardware = db.select('Hardware', ['id', 'name', 'brand', 'model', 'image_url'], 'WHERE name LIKE %s OR brand LIKE %s', [searchQuery, searchQuery])
        if (hardware != None and hardware != []):
            hardwareArray = []
            for i in hardware:
                hardwareArray.append({'id': i[0], 'name': i[1], 'brand': i[2], 'model': i[3], 'image_url': i[4]})
            return jsonify({'message': 'Hardware found.', 'hardware': hardwareArray}), 200
        return jsonify({'message': 'Nothing found.', 'hardware': []}), 200
                                
    elif searchType == 'subjects':
        subjects = db.select('Subjects', ['id', 'name', 'pfp_url'], f'WHERE name LIKE %s', [searchQuery])
        if (subjects != None and subjects != []):
            subjectArray = []
            for i in subjects:
                subjectArray.append({'id': i[0], 'name': i[1], 'pfp_url': i[2]})
            return jsonify({'message': 'Subjects found.', 'subjects': subjectArray}), 200
        return jsonify({'message': 'Nothing found.', 'subjects': []}), 200
    else:
        return jsonify({'message': 'Invalid searchType'}), 400

# ------------------------------------------
# Moderation Logs
# ------------------------------------------
@app.route('/api/logs/fetch', methods = ['GET'])
def fetchLogs():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    userID = -1
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        author = decoded['user']
        userRecord = db.select('Users', ['id', 'role'], 'WHERE username = %s', [author])
        if not userRecord:
            return jsonify({'message': 'User not found.'}), 404
        userID = userRecord[0][0]
    except jwt.ExpiredSignatureError:
        return jsonify({'message': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'message': 'Invalid token'}), 401
    if userRecord[0][1] == 'user':
        return jsonify({'message': 'Access denied.'}), 403
    logs = db.select('ModerationLogs', ['id', 'modID', 'dateTimeTaken', 'typeModerated', 'action', 'reason', 'itemID'], 'ORDER BY dateTimeTaken DESC', [])
    if logs != None and logs != []:
        logsArray = []
        for i in logs:
            logsArray.append({'id': i[0], 'modID': i[1], 'dateTimeTaken': i[2], 'typeModerated': i[3], 'action': i[4],
                              'reason': i[5], 'itemID': i[6]
                                    })
        return jsonify({'message': 'Logs found.', 'logs': logsArray}), 200
    else:
        return jsonify({'message': 'No logs found.', 'logs': []}), 200


if __name__ == '__main__':
    app.run(debug=True)
