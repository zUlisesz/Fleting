import unittest

from model import AVATARS, generate_users, make_user


class GenerateUsersTests(unittest.TestCase):
    def test_returns_the_requested_amount_and_rejects_negatives(self):
        self.assertEqual(len(generate_users(7)), 7)
        self.assertEqual(generate_users(0), [])
        with self.assertRaises(ValueError):
            generate_users(-1)

    def test_avatars_do_not_repeat_within_a_cycle(self):
        avatars = [u["avatar"] for u in generate_users(len(AVATARS), seed=1)]

        self.assertEqual(sorted(avatars), sorted(AVATARS))

    def test_seed_makes_the_profiles_repeatable(self):
        self.assertEqual(generate_users(5, seed=7), generate_users(5, seed=7))

    def test_unknown_avatar_is_rejected(self):
        with self.assertRaises(ValueError):
            make_user("/otro.png", None)


if __name__ == "__main__":
    unittest.main()
