"""
calculator.py (BEFORE - contains intentional Sonar issues for demo purposes)
"""

def add(a, b):
    return a+b

def subtract(a, b):
    return a-b

def multiply(a, b):
    return a*b

def divide(a, b):
    try:
        return a/b
    except:
        pass

def is_palindrome(text):
    l = [ch.lower() for ch in text if ch.isalnum()]
    s = ""
    for c in l:
        s = s + c
    return s == s[::-1]

def average(numbers=[]):
    return sum(numbers)/len(numbers)
