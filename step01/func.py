# def calculate(func, a,b):
#     return func(a,b)

# def add(a,b):
#     return a+b
# def sub(a,b):
#     return a-b

# calculate(add, 1,2)
# calculate(sub, 1,2)



# calculate(lambda a,b: a+b, 1,2)



"""call + back > 함수를 매개변수로 전달"""
"""클로저"""



def outer(x):  # 1. 외부 함수가 있고
  def inner(y):  # 2. 그 안에 내부 함수가 있으며
    return x + y  #    내부 함수가 외부 변수를 쓰고

  return inner  # 3. 외부 함수가 내부 함수를 반환(실행 X)한다


add_5 = outer(5)  # outer는 여기서 실행이 완전히 끝남!
print(add_5(3))  # 8 (하지만 add_5는 x=5를 여전히 기억하고 있음)
print(add_5(10))  # 15
