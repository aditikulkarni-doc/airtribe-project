
from models import Book, Member, Magazine, DVD, LibraryItem


# Create library items

book = Book("Python 101", 1, "A. Rao")

magazine = Magazine("National Geographic", 2, 123)

dvd = DVD("Inception", 3, 148)


# Create members

alice = Member("Alice", 101)

bob = Member("Bob", 102, max_items=1)


# 1. Borrowing with error handling

print("\n--- Borrowing Items ---")

try:
    alice.borrow(book)

    print("Alice borrowed:", book.describe())

    bob.borrow(book)  # Already borrowed

except ValueError as e:
    print("Could not borrow:", e)


# 2. Trigger borrow-limit error

print("\n--- Borrow Limit Test ---")

try:
    bob.borrow(magazine)
    bob.borrow(dvd)  # Should fail because limit is 1

except ValueError as e:
    print("Borrow limit error:", e)


# 3. Trigger not-borrowed error

print("\n--- Return Error Test ---")

try:
    bob.return_item(book)

except ValueError as e:
    print("Return error:", e)


# 4. Polymorphism

print("\n--- Late Fee Calculation ---")

items = [book, magazine, dvd]

for item in items:
    print(
        item.describe(),
        "-> late fee for 3 days: Rs",
        item.late_fee(3)
    )


# 5. Class attribute

print("\n--- Total Items ---")

print("Total items created:", LibraryItem.total_items)


# 6. Display borrowed titles

print("\n--- Borrowed Titles ---")

print("Alice borrowed titles:", alice.borrowed_titles())

print("Bob borrowed titles:", bob.borrowed_titles())


# 7. Return book and calculate late fee

print("\n--- Return Book ---")

try:
    fee = alice.return_item(book, days_late=3)

    print("Alice returned book successfully.")
    print("Late fee: Rs", fee)

except ValueError as e:
    print("Return error:", e)


# 8. Encapsulation demonstration

print("\n--- Encapsulation Test ---")

try:
    print(book.__available)

except AttributeError as e:
    print("Cannot access private attribute:", e)


# Access availability using public method

print("Book available:", book.is_available())
