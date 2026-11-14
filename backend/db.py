#########################################################
#   Database connection from Python 
#       1. Import mariadb module: import mariadb
#       2. Connect to a Database: connect() function
#       3. Call cursor() method on the connection 
#          to retrieve the cursor
#       4. execute() method on the cursor object
#       5. commit() on the database connection
#       6. rollback() on the database connection
#
#       URL for method documentation: https://mariadb.com/docs/connectors/mariadb-connector-python/api/cursor#cursor-methods
#########################################################
# Module Imports
import mariadb
from dotenv import load_dotenv
import sys, os

load_dotenv()
# Connect to MariaDB Server
def connect():
    try:
        conn = mariadb.connect(
            user= os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            host=os.getenv("DB_HOST"),   # You can use 'localhost' instead of the IP address
            port=3306,
            database=os.getenv("DB_NAME")
        )
    except mariadb.Error as e:
        print(f"Error connecting to MariaDB Platform: {e}")
        sys.exit(1)
    #print("\nconnecct() is done...\n")
    conn.autocommit = False
    return conn
#########################################################
# Get Cursor

#cur = conn.cursor()
#print("\ncursor() is done...\n")
#conn.autocommit = False

# Example: insert('users', ['username', 'email', 'password_hash', 'role', 'status'], [username, email, newHash, 'user', 'active'])
def insert(entity, columns, valList):
    cur, conn = None, None
    try:
        conn = connect()
        cur = conn.cursor()
        placeholders = ''
        for i in range(len(valList)):
            if i != len(valList) - 1:
                placeholders += f'%s, '
            else:
                placeholders += '%s'
        cols = ''
        for i in range(len(columns)):
            if i != len(columns) - 1:
                cols += f'{columns[i]}, '
            else:
                cols += columns[i]
        query = f"INSERT INTO {entity} ({cols}) VALUES ({placeholders});"
        cur.execute(query, valList)
        conn.commit()
        print(f'Entity {entity} successfully added ({cols}) with values ({valList}).')
    except Exception as e:
        if conn:
            conn.rollback()
        print('Insert Error:', e)
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# Example: db.select('Users', ['username', 'password_hash'], 'WHERE username = %s', [username])
def select(entity, columns = '*', where = None, parameters = None):
    cur, conn = None, None
    try:
        conn = connect()
        cur = conn.cursor()
        cols = ''
        if columns != '*' and type(columns) == type([]) and columns != []:
            for i in range(len(columns)):
                if i != len(columns) - 1:
                    cols += f'{columns[i]}, '
                else:
                    cols += columns[i]
        else:
            cols = columns
        query = f'SELECT {cols} FROM {entity}'
        if where != None:
            query += ' ' + where
        query += ';'
        cur.execute(query, parameters)
        data = cur.fetchall()
        return data
    except Exception as e:
        print('Select Error:', e)
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# Example: db.delete('Users', 'WHERE username = %s', [username])
def delete(entity, where, parameters):
    cur, conn = None, None
    try:
        conn = connect()
        cur = conn.cursor()
        if not where:
            raise ValueError('WHERE clause is mandatory')
        query = f'DELETE FROM {entity} {where};'
        cur.execute(query, parameters)
        conn.commit()
        print(f'Entity {entity} with clause {where} deleted successfully. Parameters: {parameters}')
        #print(f'Entity {entity} with clause {where} deleted successfully.' % parameters)
    except Exception as e:
        if conn:
            conn.rollback()
        print('Delete Error:', e)
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

# Example: db.update("Users", ["password_hash"], [newHash], "WHERE username = %s", [username])  
def update(entity, columns, valList, where, parameters):
    cur, conn = None, None
    try:
        conn = connect()
        cur = conn.cursor()
        if not where:
            raise ValueError('WHERE clause is mandatory')
        cols = ''
        for i in range(len(columns)):
            if i != len(columns) - 1:
                cols += f'{columns[i]} = %s, '
            else:
                cols += f'{columns[i]} = %s'
        if type(parameters) != type(valList):
            raise TypeError('valList and parameters are not the same type.')
        elif type(parameters) != type([]):
            raise TypeError('The parameters are not formatted as a list.')
        
        allParameters = valList + parameters
        query = f'UPDATE {entity} SET {cols} {where};'
        cur.execute(query, allParameters)
        conn.commit()
        print(f'Entity {entity} with clause {where} updated successfully. Parameters: {parameters}')
        # print(f'Entity {entity} with clause {where} updated successfully.' % parameters)
    except Exception as e:
        if conn:
            conn.rollback()
        print('Update Error:', e)
        raise e
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

def main():
    print('Insertion:')
    insert('Users', ['username', 'email', 'password_hash', 'role', 'status'], ['username', 'email', 'newHash', 'user', 'active'])
    print(select('Users', ['*']))

    print('Update:')
    update("Users", ["password_hash"], ['newerHash'], "WHERE username = %s", ['username'])
    print(select('Users', ['username', 'password_hash'], 'WHERE username = %s', ['username']))

    print('Deletion:')
    delete('Users', 'WHERE username = %s', ['username'])
    print(select('Users', ['*']))

if __name__ == '__main__':
    main()
