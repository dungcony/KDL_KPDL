"""
Query Service - Thực thi các câu lệnh SQL tùy chỉnh
Cung cấp các dịch vụ: thực thi SQL, query builder
"""


from .base_service import BaseService


class QueryService(BaseService):
    """Quản lý các service thực thi câu lệnh SQL"""
    
    def execute_custom_query(self, query: str):
        """
        Thực thi câu lệnh SQL tùy chỉnh
        
        Args:
            query: Câu lệnh SQL
        """
        if not self.connect():
            return
        
        try:
            print(f"\nThực thi: {query}\n")
            self.cursor.execute(query)
            
            # Nếu là SELECT, hiển thị kết quả
            if query.strip().upper().startswith('SELECT'):
                columns = [desc[0] for desc in self.cursor.description]
                rows = self.cursor.fetchall()
                
                print(" | ".join(columns))
                print("-" * (len(" | ".join(columns)) + 20))
                
                for row in rows:
                    print(" | ".join(str(val) for val in row))
                
                print(f"\nTổng: {len(rows)} bản ghi")
            else:
                self.conn.commit()
                print(f"✓ Thực thi thành công")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi SQL: {e}")
        finally:
            self.disconnect()
    
    def execute_multiple_queries(self, queries: list):
        """
        Thực thi nhiều câu lệnh SQL
        
        Args:
            queries: Danh sách các câu lệnh SQL
        """
        if not self.connect():
            return
        
        try:
            for i, query in enumerate(queries, 1):
                print(f"\n[Query {i}] {query}")
                self.cursor.execute(query)
                
                if query.strip().upper().startswith('SELECT'):
                    rows = self.cursor.fetchall()
                    print(f"Result: {len(rows)} bản ghi")
                else:
                    self.conn.commit()
                    print("✓ Thực thi thành công")
            
        except sqlite3.Error as e:
            print(f"✗ Lỗi SQL: {e}")
        finally:
            self.disconnect()
