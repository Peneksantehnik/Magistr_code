files = input().lower().split()
print(sum((s.endswith('.pdf') for s in files)), sum((s.endswith('.docx') for s in files)))
