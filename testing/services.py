import random
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q
from vocabulary.models import Vocabulary
from .models import TestSession, TestQuestion


class TestService:
    """
    Test yaratish va boshqarish xizmati
    """

    def __init__(self, user):
        self.user = user

    def should_take_test(self):
        """
        Foydalanuvchi test topshirishi kerakmi?
        """
        today = timezone.now().date()

        # Bugun test topshirganmi?
        today_test = TestSession.objects.filter(
            user=self.user,
            date__date=today,
            is_completed=True
        ).exists()

        if today_test:
            return False

        # Kamida 5 ta so'z bormi?
        word_count = Vocabulary.objects.filter(user=self.user).count()
        if word_count < 5:
            return False

        return True

    def get_test_words(self, max_questions=15):
        """
        Test uchun so'zlarni tanlash (ehtimollik asosida)
        """
        all_words = Vocabulary.objects.filter(user=self.user)

        if all_words.count() < 5:
            return []

        today = timezone.now().date()
        selected_words = []

        for word in all_words:
            days_old = (today - word.date_added.date()).days

            # Kun asosida ehtimollik
            if days_old <= 3:
                time_probability = 0.6
            elif days_old <= 7:
                time_probability = 0.4
            else:
                time_probability = 0.2

            # TUZATISH: mastery_level ni int ga aylantirish
            try:
                mastery = int(word.mastery_level)
            except (ValueError, TypeError):
                mastery = 0

            # Mastery asosida ehtimollik
            if mastery <= 30:
                mastery_probability = 0.7
            elif mastery <= 70:
                mastery_probability = 0.5
            else:
                mastery_probability = 0.3

            # Umumiy ehtimollik
            final_probability = (time_probability + mastery_probability) / 2

            # Tasodifiy tanlash
            if random.random() < final_probability:
                selected_words.append(word)

        # Agar juda ko'p so'z tanlangan bo'lsa, tasodifiy qisqartirish
        if len(selected_words) > max_questions:
            selected_words = random.sample(selected_words, max_questions)

        # Agar juda kam bo'lsa, tasodifiy qo'shimcha qo'shish
        if len(selected_words) < 5 and all_words.count() >= 5:
            remaining = list(all_words.exclude(id__in=[w.id for w in selected_words]))
            needed = min(5 - len(selected_words), len(remaining))
            selected_words.extend(random.sample(remaining, needed))

        # Aralashtirib qo'yish
        random.shuffle(selected_words)

        return selected_words

    def create_test_session(self):
        """
        Yangi test sessiyasini yaratish
        """
        words = self.get_test_words()

        if not words:
            return None

        # Test sessiyasi yaratish
        test_session = TestSession.objects.create(
            user=self.user,
            total_questions=len(words),
            test_type='mixed',
            is_completed=False
        )

        # Har bir so'z uchun savol yaratish
        for word in words:
            # Tasodifiy test turi tanlash
            question_types = ['en_to_uz', 'uz_to_en']
            question_type = random.choice(question_types)

            if question_type == 'en_to_uz':
                question_text = word.english_word
                correct_answer = word.uzbek_translation
            else:
                question_text = word.uzbek_translation
                correct_answer = word.english_word

            TestQuestion.objects.create(
                test_session=test_session,
                vocabulary=word,
                question_text=question_text,
                correct_answer=correct_answer,
                question_type=question_type
            )

        return test_session

    def get_active_test(self):
        """
        Faol (tugallanmagan) testni olish
        """
        today = timezone.now().date()

        return TestSession.objects.filter(
            user=self.user,
            date__date=today,
            is_completed=False
        ).first()

    def submit_test(self, test_session, answers):
        """
        Test javoblarini tekshirish va natijani hisoblash

        answers = {
            question_id: user_answer,
            ...
        }
        """
        questions = test_session.questions.all()
        correct_count = 0

        for question in questions:
            user_answer = answers.get(str(question.id), '').strip().lower()
            correct_answer = question.correct_answer.strip().lower()

            is_correct = (user_answer == correct_answer)

            # Savol natijasini saqlash
            question.user_answer = user_answer
            question.is_correct = is_correct
            question.save()

            if is_correct:
                correct_count += 1

            # Vocabulary mastery yangilash
            question.vocabulary.update_mastery(is_correct)

        # Test natijasini hisoblash
        test_session.correct_answers = correct_count
        test_session.calculate_score()
        test_session.is_completed = True
        test_session.save()

        # Foydalanuvchi ballarini yangilash
        self.user.total_points += test_session.points_earned
        self.user.save()

        # Daily progress yangilash
        from vocabulary.models import DailyProgress
        today = timezone.now().date()

        daily_progress, created = DailyProgress.objects.get_or_create(
            user=self.user,
            date=today
        )

        daily_progress.has_completed_test = True
        daily_progress.words_tested_count = test_session.total_questions
        daily_progress.test_score = test_session.score_percentage
        daily_progress.points_earned += test_session.points_earned
        daily_progress.save()

        return test_session