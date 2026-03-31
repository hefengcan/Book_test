# 验证Category模型是否已从代码中删除
print("验证Category模型是否已从代码中删除...")

try:
    from app.models import Category
    print("错误: Category模型仍然存在于代码中！")
except ImportError:
    print("成功: Category模型已从代码中删除！")

print("\n验证完成！")