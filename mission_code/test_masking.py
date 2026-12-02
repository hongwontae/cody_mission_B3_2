from main import mask_sensitive_data

diff = """
+ api_key = "example_api_key"
+ password = "example_password"
+ email = "student@example.com"
+ token = "example_token"
+ age = 20
"""

result = mask_sensitive_data(diff)

print("=== 마스킹 전 ===")
print(diff)

print("=== 마스킹 후 ===")
print(result)

assert "example_api_key" not in result
assert "example_password" not in result
assert "student@example.com" not in result
assert "example_token" not in result
assert "age = 20" in result

print("민감정보 마스킹 테스트 성공")