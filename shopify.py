import random
import string
import json
from datetime import datetime
class TrieNode:
    def __init__(self):
        self.children = {}
        self.end = False
class Trie:
    def __init__(self):
        self.root = TrieNode()
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.end = True
    def _dfs(self, node, prefix, results):
        if node.end:
            results.append(prefix)
        for ch in node.children:
            self._dfs(node.children[ch], prefix + ch, results)
    def starts_with(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node.children:
                return []
            node = node.children[ch]
        results = []
        self._dfs(node, prefix, results)
        return results
class Coupon:
    def __init__(self, code, discount, expiry):
        self.code = code
        self.discount = discount
        self.expiry = expiry
        self.usage = 0
    def to_dict(self):
        return {
            "code": self.code,
            "discount": self.discount,
            "expiry": self.expiry,
            "usage": self.usage
        }
class CouponManager:
    def __init__(self, filename="coupons.json"):
        self.filename = filename 
        self.coupons = {}
        self.trie = Trie()
        self.load()
    def load(self):
        try:
            with open(self.filename, "r") as f:
                data = json.load(f)
                for item in data:
                    c = Coupon(item["code"], item["discount"], item["expiry"])
                    c.usage = item["usage"]
                    self.coupons[c.code] = c
                    self.trie.insert(c.code)
        except:
            pass
    def save(self):
        with open(self.filename, "w") as f:
            json.dump([c.to_dict() for c in self.coupons.values()], f, indent=2)
    def generate_code(self, length=6):
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
    def add_coupon(self, discount, expiry):
        code = self.generate_code()
        coupon = Coupon(code, discount, expiry)
        self.coupons[code] = coupon
        self.trie.insert(code)
        self.save()
        print(f"✅ Coupon created: {code}")
    def bulk_create(self, count, discount, expiry):
        for _ in range(count):
            self.add_coupon(discount, expiry)
    def apply_coupon(self, code, amount):
        if code not in self.coupons:
            print("❌ Invalid coupon")
            return
        coupon = self.coupons[code]
        if datetime.strptime(coupon.expiry, "%Y-%m-%d") < datetime.now():
            print("❌ Coupon expired")
            return
        discount_value = amount * coupon.discount / 100
        final = amount - discount_value
        coupon.usage += 1
        self.save()
        print(f"🎉 Discount Applied! Final price: {final}")
    def search_prefix(self, prefix):
        matches = self.trie.starts_with(prefix)
        print("Matching coupons:", matches)
    def top_used(self):
        sorted_coupons = sorted(
            self.coupons.values(),
            key=lambda x: x.usage,
            reverse=True
        )
        print("\n📊 Top Used Coupons")
        for c in sorted_coupons[:5]:
            print(c.code, "used", c.usage, "times")
    def view_all(self):
        print("\n📋 All Coupons")
        for c in self.coupons.values():
            print(c.code, "|", c.discount, "% | expiry:", c.expiry, "| used:", c.usage)
def menu():
    manager = CouponManager()
    while True:
        print("\n====== Shopify Discount Manager ======")
        print("1. Add Coupon")
        print("2. Bulk Create Coupons")
        print("3. Apply Coupon")
        print("4. Search Coupon (prefix)")
        print("5. View All")
        print("6. Analytics")
        print("7. Exit")
        choice = input("Enter choice: ")
        if choice == "1":
            d = int(input("Discount %: "))
            e = input("Expiry (YYYY-MM-DD): ")
            manager.add_coupon(d, e)
        elif choice == "2":
            c = int(input("How many: "))
            d = int(input("Discount %: "))
            e = input("Expiry (YYYY-MM-DD): ")
            manager.bulk_create(c, d, e)
        elif choice == "3":
            code = input("Enter coupon: ").upper()
            amount = float(input("Cart amount: "))
            manager.apply_coupon(code, amount)
        elif choice == "4":
            p = input("Prefix: ").upper()
            manager.search_prefix(p)
        elif choice == "5":
            manager.view_all()
        elif choice == "6":
            manager.top_used()
        elif choice == "7":
            break
        else:
            print("Invalid option")
if __name__ == "__main__":
    menu()