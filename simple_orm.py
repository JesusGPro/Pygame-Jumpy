import sqlite3
import pandas as pd

class SimpleORM:
    all_types = ['INTEGER', 'REAL', 'TEXT', 'BLOB', 'NULL']

    def __init__(self, db_name):
        """Initialize the ORM with the database name."""
        self.db_name = f"{db_name}.db"
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
    
    @property
    def info(self):
        print(
        """
        Example:
        my_database = SimpleORM('example')
        fields = ['name', 'age', 'height', 'is_active']
        types = ['TEXT', 'INTEGER', 'REAL', 'INTEGER']
        values = ['Jesus', '54', '1.7m', 'Yes', 'Pepe', '45', '1.9m', 'No']
        simple_value = ['Roberto', 23, 1.8, 'Yes']
        list_to_update = {'name': 'Juanjo', 'height': 1.75}

        my_database.info
        my_database.information()
        my_database.create_table('users', fields, types)
        my_database.insert('users', fields, values)
        my_database.insert('users', fields, simple_value)
        my_database.delete('users', "id", 23)
        my_database.delete('users', 'name', 'Bartolo')
        my_database.delete2('users', 'name', 'Juanjo', 'height', '1.9')
        my_database.delete2('users', 'name', 'Jesus', 'height', '1.7m')
        my_database.delete_all('users')
        my_database.update('users', list_to_update, "id", 20)
        my_database.update('users', list_to_update, "height", 1.5)
        my_database.select_all('users')
        my_database.select_csv('users')
        my_database.select_column('users', 'name')
        my_database.select_row('users', 17)
        my_database.select_row_field('users', 'name', 'Juan')
        my_database.select_row_field('users', 'age', 45)


        my_database.close()
        """
        )    

    def information(self):
        print(
        """
        Example:
        my_database = SimpleORM('example')
        fields = ['name', 'age', 'height', 'is_active']
        types = ['TEXT', 'INTEGER', 'REAL', 'INTEGER']
        values = ['Jesus', '54', '1.7m', 'Yes', 'Pepe', '45', '1.9m', 'No']
        simple_value = ['Roberto', 23, 1.8, 'Yes']
        list_to_update = {'name': 'Juanjo', 'height': 1.75}
        
        my_database.info
        my_database.information()
        my_database.create_table('users', fields, types)
        my_database.insert('users', fields, values)
        my_database.insert('users', fields, simple_value)
        my_database.delete('users', "id", 23)
        my_database.delete('users', 'name', 'Bartolo')
        my_database.delete2('users', 'name', 'Juanjo', 'height', '1.9')
        my_database.delete2('users', 'name', 'Jesus', 'height', '1.7m')
        my_database.delete_all('users')
        my_database.update('users', list_to_update, "id", 20)
        my_database.update('users', list_to_update, "height", 1.5)
        my_database.select_all('users')
        my_database.select_csv('users')
        my_database.select_column('users', 'name')
        my_database.select_row('users', 17)
        my_database.select_row_field('users', 'name', 'Juan')
        my_database.select_row_field('users', 'age', 45)


        my_database.close()
        """
        )    

    def create_table(self, table, fields, types):
        """Create a table with the specified fields and types."""
        if isinstance(fields, list) == False:
            fields = [fields]
    
        if isinstance(types, list) == False:
            types = [types]

        if len(fields) != len(types):
            raise ValueError("The number of fields must match the number of types.")
        
        for field_type in types:
            if field_type not in self.all_types:
                raise ValueError("Invalid type. Choose from: {}".format(self.all_types))

        # Construct the fields part of the SQL statement
        fields_definition = ",\n".join(f"{field} {field_type}" for field, field_type in zip(fields, types))

        self.cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {table} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {fields_definition}
        )
        ''')

        print(f"Table {table} created successfully!.")
        # Commit the changes
        self.conn.commit()
    
    def insert(self, table, fields, values):
        if isinstance(fields, list) == False:
            fields = [fields]
    
        if isinstance(values, list) == False:
            values = [values]

        if len(fields) == len(values):        
            fields_str = ", ".join(fields)

            placeholders = "".join("?,") * len(fields)
            placeholders = placeholders[:-1]   
            
            query = f"INSERT INTO {table} ({fields_str}) VALUES ({placeholders})"
            
            self.cursor.execute(query, values)
            print(f"Data inserted into table '{table}' successfully.")
            self.conn.commit()

        elif len(values) % len(fields) == 0:
            division = int(len(values) / len(fields))
            
            matrix = []
            for i in range(division):
                row = []  # Create a new row for each i
                for j in range(len(fields)):
                    index = i * len(fields) + j # calculate the correct index
                    row.append(values[index])
                matrix.append(row)
            
            for row in matrix:
                fields_str = ", ".join(fields)
        
                placeholders = "".join("?,") * len(fields)
                placeholders = placeholders[:-1]  
                
                query = f"INSERT INTO {table} ({fields_str}) VALUES ({placeholders})"
                
                self.cursor.execute(query, row)
                self.conn.commit()

            print(f"Data inserted into table '{table}' successfully.")
        
        else:
            print(f"Invalid number of values related to fields. Must be a multiple of {len(fields)}")
    
    
    def delete(self, table, field, value):
        if isinstance(value, float):
            query = f"DELETE FROM {table} WHERE {field} = {value}"
        elif isinstance(value, int):
            query = f"DELETE FROM {table} WHERE {field} = {value}"
        else:
            query = f"DELETE FROM {table} WHERE {field} = '{value}'"
        
        self.cursor.execute(query)
        self.conn.commit()
        print(f"Data in Table '{table}' with {field} = {value}, has been deleted successfully.")

    def delete2(self, table, field1, value1, field2, value2):
        query = f"DELETE FROM {table} WHERE {field1} = '{value1}' and {field2} = '{value2}'"
        
        self.cursor.execute(query)
        self.conn.commit()
        print(f"Data in Table '{table}' has been deleted successfully.")
        
    
    def delete_all(self, table):
        query = f"DELETE FROM {table}"
        self.cursor.execute(query)
        self.conn.commit()
        print(f"All data in Table '{table}' deleted successfully.")

    def delete_table(self, table):
        query = f"DROP TABLE {table}"
        self.cursor.execute(query)
        self.conn.commit()
        print(f"Table '{table}' deleted successfully.")


    def update(self, table, list_to_update, field, value_of_field):
        data_to_update_parts = []

        if isinstance(list_to_update, list):
            for i in range(0, len(list_to_update), 2):
                key = list_to_update[i]
                value = list_to_update[i+1]
                if isinstance(value, str):
                    data_to_update_parts.append(f"{key} = '{value}'")
                else:
                    data_to_update_parts.append(f"{key} = {value}")
            
            data_to_update = ", ".join(data_to_update_parts)

        elif isinstance(list_to_update, dict):
            for key, value in list_to_update.items():
                if isinstance(value, str):
                    data_to_update_parts.append(f"{key} = '{value}'")
                else:
                    data_to_update_parts.append(f"{key} = {value}")
                
                data_to_update = ", ".join(data_to_update_parts)

        if isinstance(value, float):       
            query = f"UPDATE {table} SET {data_to_update} WHERE {field} = {value_of_field}"
        elif isinstance(value, int):
            query = f"UPDATE {table} SET {data_to_update} WHERE {field} = {value_of_field}"
        else:
            query = f"UPDATE {table} SET {data_to_update} WHERE {field} = '{value_of_field}'"
        
        print(query)

        self.cursor.execute(query)        
        self.conn.commit()

        print(f"Table '{table}' updated successfully.")

    def select_all(self, table):
        query = f"SELECT * FROM {table}"
        data = self.cursor.execute(query)

        [print(datum) for datum in data]

    def select_csv(self, table):
        query = f"SELECT * FROM {table}"
        data = self.cursor.execute(query)
        df = pd.DataFrame(data)
        df.to_csv('DataBase.csv', index=False, header=False)

    def select_column(self, table, column):
        query = f"SELECT {column} FROM {table}"
        data = self.cursor.execute(query)
        [print(datum) for datum in data]

    def select_row_field(self, table, condition_column, condition_value):
        # Ensure the condition_value is properly quoted for SQL if it's a string
        if isinstance(condition_value, str):
            # Using parameterized query to prevent SQL injection and handle quotes
            query = f"SELECT * FROM {table} WHERE {condition_column} = ?"
            data = self.cursor.execute(query, (condition_value,))
            
        else:
            # For numeric values, no quotes are needed
            query = f"SELECT * FROM {table} WHERE {condition_column} = {condition_value}"
            data = self.cursor.execute(query)
            
        # Fetch column names from cursor description
        columns = [description[0] for description in self.cursor.description]
        # columns = []
        # for description in self.cursor.description:
        #     columns.append(description[0])

        # Create DataFrame from fetched data and column names
        df = pd.DataFrame(data.fetchall(), columns=columns)
        print(df)

    def select_row(self, table, row_number):       
        # For numeric values, no quotes are needed
        query = f"SELECT * FROM {table} WHERE id = {row_number}"
        data = self.cursor.execute(query)
            
        # Fetch column names from cursor description
        columns = [description[0] for description in self.cursor.description]
        # columns = []
        # for description in self.cursor.description:
        #     columns.append(description[0])

        # Create DataFrame from fetched data and column names
        df = pd.DataFrame(data.fetchall(), columns=columns)
        print(df)

    def select_top_scores(self, table, column, score_numbers=3):
        # Order by 'score' in descending order and limit to the top 3
        # query = f"SELECT * FROM {table} ORDER BY {column} DESC LIMIT 3"
        query = f"SELECT * FROM {table} ORDER BY {column} DESC LIMIT {score_numbers}"
        data = self.cursor.execute(query)

        # Fetch column names from cursor description
        # columns = [description[0] for description in self.cursor.description]

        return data.fetchall()

    def close(self):
        """Closes the database connection."""
        if self.conn:
            self.conn.close()



# Example usage
# if __name__ == "__main__":
    # orm = SimpleORM('example')
    # fields = ['name', 'age', 'height', 'is_active']
    # types = ['TEXT', 'INTEGER', 'REAL', 'INTEGER']  # Use INTEGER for BOOLEAN
    # orm.create_table('users', fields, types)
    
