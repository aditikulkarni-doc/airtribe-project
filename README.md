Library Management System
Project Overview
This project is a simple Library Management System developed using Python. It manages different types of library items such as Books, Magazines, and DVDs. Members can borrow and return items, check availability, and calculate late return fees.

The project demonstrates important Object-Oriented Programming (OOP) concepts through a practical example.

Features
Create and manage Books, Magazines, and DVDs.
Track whether library items are available or borrowed.
Allow members to borrow and return items.
Set borrowing limits for members.
Handle errors when an item is already borrowed or a borrowing limit is reached.
Calculate late fees based on the type of item.
Track the total number of library items created.
Concepts Learned
1. Classes and Objects
Learned how to create classes and objects in Python. For example, Book, Magazine, DVD, and Member are classes, while individual books and members are objects.

2. Constructors (__init__)
Learned how constructors initialize object attributes when an object is created.

3. Inheritance
Learned how child classes such as Book, Magazine, and DVD inherit common properties and methods from the parent class LibraryItem.

4. Encapsulation
Learned how to protect data using private attributes such as __available and __borrowed, and access information through public methods.

5. Abstraction
Learned how to use the ABC module and abstract methods to define a common structure for library items. The abstract late_fee() method ensures that every child class provides its own implementation.

6. Polymorphism
Learned how different classes can implement the same method differently. Book, Magazine, and DVD each calculate late fees using different daily rates.

7. Class Attributes
Learned how class attributes are shared across objects. The total_items attribute tracks the total number of library items created.

8. Method Overriding
Learned how child classes can provide their own implementations of methods inherited from a parent class.

9. Exception Handling
Learned how to use try, except, and raise ValueError to handle errors such as borrowing an unavailable item or returning an item that was not borrowed.

10. Lists and Methods
Learned how to store borrowed items in a private list, add and remove objects, and return borrowed item titles using methods.

11. The super() Function
Learned how to call the parent class constructor using super().__init__() to reuse common initialization code.