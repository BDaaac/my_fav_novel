<p align="center"><a href="https://bdaaac.github.io/my_fav_novel/"><img src=".github/readme/head.webp" width="576" align="top" alt="Архив новелл. Прокат прочитанного: на каждой кассете одна новелла и досье её героев"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/escape-hotel/"><img src=".github/readme/escape-hotel.webp" width="576" align="top" alt="Побег из отеля. Картотека гостей, 10 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/reverend-gu/"><img src=".github/readme/reverend-gu.webp" width="576" align="top" alt="Преподобный Гу. Свиток на пять томов, 152 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/my-house-of-horrors/"><img src=".github/readme/my-house-of-horrors.webp" width="576" align="top" alt="Мой дом ужасов. Доска с уликами, 35 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/baccano/"><img src=".github/readme/baccano.webp" width="576" align="top" alt="Шумиха! Справки агентства, 27 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/passivki/"><img src=".github/readme/passivki.webp" width="576" align="top" alt="Пассивки. Таблички летописца, 27 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/lord-of-mysteries/"><img src=".github/readme/lord-of-mysteries.webp" width="576" align="top" alt="Повелитель тайн. Оккультный архив, 20 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/avatar-king/"><img src=".github/readme/avatar-king.webp" width="576" align="top" alt="Аватар короля. Монитор C-47, 25 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/books/ghost-work/"><img src=".github/readme/ghost-work.webp" width="576" align="top" alt="Работа с призраками. Личные дела на VHS, 43 досье"></a><br><a href="https://bdaaac.github.io/my_fav_novel/"><img src=".github/readme/total.webp" width="576" align="top" alt="Итого 339 досье. Открыть архив. В досье спойлеры, возврату не подлежат"></a></p>

Это мой архив любимых новелл: **[bdaaac.github.io/my_fav_novel](https://bdaaac.github.io/my_fav_novel/)**

Чек кликабельный: нажмите на позицию, и откроется её архив.

### Что на кассетах

На главной стоят видеокассеты, по одной на новеллу.

<p align="center"><a href="https://bdaaac.github.io/my_fav_novel/"><img src=".github/readme/site/shelf.webp" width="100%" alt="Полка с видеокассетами на главной странице"></a></p>

За каждой свой архив, и устроен он так, как это могло бы выглядеть в мире самой книги. Героев «Пассивок» ищут по табличкам на столе летописца, «Аватар короля» загружается как игровой клиент, а дела «Дома ужасов» приколоты к доске.

<p align="center">
<a href="https://bdaaac.github.io/my_fav_novel/books/passivki/"><img src=".github/readme/site/passivki.webp" width="49%" alt="Пассивки: стол летописца с диском и табличками героев"></a>
<a href="https://bdaaac.github.io/my_fav_novel/books/avatar-king/"><img src=".github/readme/site/avatar-king.webp" width="49%" alt="Аватар короля: игровой клиент на мониторе интернет-кафе"></a>
<a href="https://bdaaac.github.io/my_fav_novel/books/my-house-of-horrors/"><img src=".github/readme/site/my-house-of-horrors.webp" width="49%" alt="Мой дом ужасов: доска с фотографиями и уликами"></a>
<a href="https://bdaaac.github.io/my_fav_novel/books/ghost-work/"><img src=".github/readme/site/ghost-work.webp" width="49%" alt="Работа с призраками: ночной офис со старым телевизором и кассетами"></a>
<a href="https://bdaaac.github.io/my_fav_novel/books/reverend-gu/"><img src=".github/readme/site/reverend-gu.webp" width="49%" alt="Преподобный Гу: свитки по томам и нефритовые таблички героев"></a>
<a href="https://bdaaac.github.io/my_fav_novel/books/baccano/"><img src=".github/readme/site/baccano.webp" width="49%" alt="Шумиха!: папки с делами на столе информационного агентства"></a>
</p>

### Забрать домой

```bash
git clone https://github.com/BDaaac/my_fav_novel.git
cd my_fav_novel
npm ci
npm run dev
```

Архив откроется на [localhost:3000](http://localhost:3000). Внутри Next.js, React и TypeScript, движение на GSAP, кассеты на three.js. Каждый push в `main` сам обновляет сайт на GitHub Pages.

Чек печатает [`scripts/readme-receipt.py`](scripts/readme-receipt.py). Когда досье станет больше, поправьте числа в начале файла и запустите его снова: «итого» он посчитает сам.

### Мелким шрифтом

Проект фанатский и некоммерческий. Новеллы, их миры и герои принадлежат авторам и правообладателям. Страница «Работы с призраками» использует cool-retro-term и распространяется [по GPL-3.0](public/art/ghost-work/LICENSE.txt).
