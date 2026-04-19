from app.calculations import add


def test_add():
    print("Testing add function")
    add_two = add(2, 3)

    assert add_two == 5


test_add()
