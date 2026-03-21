import sqlite3

conn = sqlite3.connect('ccs.db')
c = conn.cursor()
c.execute('SELECT * FROM users')
rows = c.fetchall()

print(f"{'ID':<5} {'ID Number':<15} {'Lastname':<12} {'Firstname':<12} {'Middlename':<12} {'Course':<8} {'Level':<6} {'Email':<25} {'Address':<15}")
print('-' * 110)

for row in rows:
    print(f"{row[0]:<5} {row[1]:<15} {row[2]:<12} {row[3]:<12} {str(row[4]):<12} {row[5]:<8} {str(row[6]):<6} {row[7]:<25} {row[8]:<15}")

conn.close()