import math
import sqlite3
import time
class FDataBase:
    def __init__(self, db):
        self.__db = db
        self.__cur = db.cursor()

    def addExpense(self, name, cost, category, user_id):
        try:
            tm = math.floor(time.time())
            self.__cur.execute("INSERT INTO expenses VALUES(NULL,?,?,?,?,?)", (name, cost, category, tm, user_id))
            self.__db.commit()
        except sqlite3.Error as e:
            print("Ошибка добавления в БД" + str(e))
            return False
        return True

    def addIncome(self,source,cost,user_id):
        try:
            tm=math.floor(time.time())
            self.__cur.execute("INSERT INTO income VALUES(NULL,?,?,?,?)",(source,cost,tm, user_id))
            self.__db.commit()
        except sqlite3.Error as e:
            print("Ошибка добавления в БД"+str(e))
            return False

        return True

    def getExpenses(self, user_id):
        try:
            self.__cur.execute(
                "SELECT id, name, cost, category, time FROM expenses WHERE user_id = ? ORDER BY time DESC", (user_id,))
            res = self.__cur.fetchall()
            if res:
                return res
        except sqlite3.Error as e:
            print("Ошибка получения расходов из БД: " + str(e))

        return []

    def getIncomes(self, user_id):
        try:
            self.__cur.execute("SELECT id, source, amount, time FROM income WHERE user_id = ? ORDER BY time DESC",
                               (user_id,))
            res = self.__cur.fetchall()
            if res:
                return res
        except sqlite3.Error as e:
            print("Ошибка получения доходов из БД: " + str(e))

        return []

    def deleteRecord(self, record_id, user_id):
        try:
            self.__cur.execute("DELETE FROM expenses WHERE id = ? AND user_id = ?", (record_id, user_id))
            self.__cur.execute("DELETE FROM income WHERE id = ? AND user_id = ?", (record_id, user_id))
            self.__db.commit()
            return True
        except sqlite3.Error as e:
            print("Ошибка при удалении записи из БД: " + str(e))
            return False


    def addUser(self,name,email,hpsw):
        try:
            self.__cur.execute(f"SELECT COUNT() as 'count' FROM users WHERE email LIKE '{email}'")
            res = self.__cur.fetchone()
            if res['count']>0:
                print("Пользователь с таким email уже существует")
                return False

            tm = math.floor(time.time())
            self.__cur.execute("INSERT INTO users VALUES(NULL,?,?,?,?)", (name,email,hpsw,tm))
            self.__db.commit()
        except sqlite3.Error as e:
            print("Ошибка добавления в БД "+str(e))
            return False
        return True

    def getUser(self,user_id):
        try:
            self.__cur.execute(f"SELECT * FROM users WHERE id = {user_id} LIMIT 1")
            res = self.__cur.fetchone()
            if not res:
                print("Пользователь не найден")
                return False

            return res
        except sqlite3.Error as e:
            print("Ошибка получения данных " + str(e))
        return False

    def getUserByEmail(self, email):
        try:
            self.__cur.execute("SELECT * FROM users WHERE email = ? LIMIT 1", (email,))
            res = self.__cur.fetchone()
            if not res:
                print("Пользователь не найден")
                return False

            return res
        except sqlite3.Error as e:
            print("Ошибка получения данных " + str(e))
        return False