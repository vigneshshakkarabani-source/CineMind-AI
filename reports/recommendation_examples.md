# Eight offline recommendation cases

## Most active

Input `{'user_id': 414}`. Training history 2300. Selected popularity. Highest validation NDCG@10 for returning users. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|58559|Dark Knight, The (2008)|Action, Crime, Drama, IMAX|97.000000|97 training viewers rated this film at least four stars.|
|2|79132|Inception (2010)|Action, Crime, Drama, IMAX, Mystery, Sci-Fi, Thriller|92.000000|92 training viewers rated this film at least four stars.|
|3|1258|Shining, The (1980)|Horror|63.000000|63 training viewers rated this film at least four stars.|
|4|60069|WALL·E (2008)|Adventure, Animation, Children, Romance, Sci-Fi|59.000000|59 training viewers rated this film at least four stars.|
|5|2324|Life Is Beautiful (La Vita è bella) (1997)|Comedy, Drama, Romance, War|58.000000|58 training viewers rated this film at least four stars.|
|6|68157|Inglourious Basterds (2009)|Action, Drama, War|57.000000|57 training viewers rated this film at least four stars.|
|7|68954|Up (2009)|Adventure, Animation, Children, Drama|56.000000|56 training viewers rated this film at least four stars.|
|8|1219|Psycho (1960)|Crime, Horror|55.000000|55 training viewers rated this film at least four stars.|
|9|8368|Harry Potter and the Prisoner of Azkaban (2004)|Adventure, Fantasy, IMAX|54.000000|54 training viewers rated this film at least four stars.|
|10|1203|12 Angry Men (1957)|Drama|43.000000|43 training viewers rated this film at least four stars.|

## Short history

Input `{'user_id': 544}`. Training history 10. Selected popularity. Highest validation NDCG@10 for returning users. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|318|Shawshank Redemption, The (1994)|Crime, Drama|239.000000|239 training viewers rated this film at least four stars.|
|2|356|Forrest Gump (1994)|Comedy, Drama, Romance, War|227.000000|227 training viewers rated this film at least four stars.|
|3|296|Pulp Fiction (1994)|Comedy, Crime, Drama, Thriller|217.000000|217 training viewers rated this film at least four stars.|
|4|2571|Matrix, The (1999)|Action, Sci-Fi, Thriller|208.000000|208 training viewers rated this film at least four stars.|
|5|593|Silence of the Lambs, The (1991)|Crime, Horror, Thriller|206.000000|206 training viewers rated this film at least four stars.|
|6|260|Star Wars: Episode IV - A New Hope (1977)|Action, Adventure, Sci-Fi|190.000000|190 training viewers rated this film at least four stars.|
|7|2959|Fight Club (1999)|Action, Crime, Drama, Thriller|159.000000|159 training viewers rated this film at least four stars.|
|8|1196|Star Wars: Episode V - The Empire Strikes Back (1980)|Action, Adventure, Sci-Fi|156.000000|156 training viewers rated this film at least four stars.|
|9|110|Braveheart (1995)|Action, Drama, War|154.000000|154 training viewers rated this film at least four stars.|
|10|527|Schindler's List (1993)|Drama, War|148.000000|148 training viewers rated this film at least four stars.|

## Three action favorites

Input `{'favorite_movie_ids': [2571, 260, 2959]}`. Training history 0. Selected content. Explicit movie or genre preferences. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|66|Lawnmower Man 2: Beyond Cyberspace (1996)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|2|76|Screamers (1995)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|3|172|Johnny Mnemonic (1995)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|4|338|Virtuosity (1995)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|5|379|Timecop (1994)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|6|541|Blade Runner (1982)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|7|692|Solo (1996)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|8|748|Arrival, The (1996)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|9|1240|Terminator, The (1984)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|
|10|1882|Godzilla (1998)|Action, Sci-Fi, Thriller|0.903696|Matching genres include Action, Sci-Fi, Thriller.|

## Genre preferences

Input `{'preferred_genres': ['Comedy', 'Romance']}`. Training history 0. Selected content. Explicit movie or genre preferences. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|3|Grumpier Old Men (1995)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|2|7|Sabrina (1995)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|3|39|Clueless (1995)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|4|64|Two if by Sea (1996)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|5|68|French Twist (Gazon maudit) (1995)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|6|118|If Lucy Fell (1996)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|7|122|Boomerang (1992)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|8|129|Pie in the Sky (1996)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|9|180|Mallrats (1995)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|
|10|186|Nine Months (1995)|Comedy, Romance|1.000000|Matching genres include Comedy, Romance.|

## Shutter Island

Input `{'favorite_movie_ids': [74458]}`. Training history 0. Selected content. Explicit movie or genre preferences. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|350|Client, The (1994)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|2|965|39 Steps, The (1935)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|3|1625|Game, The (1997)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|4|1645|The Devil's Advocate (1997)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|5|1889|Insomnia (1997)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|6|2076|Blue Velvet (1986)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|7|2208|Lady Vanishes, The (1938)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|8|2505|8MM (1999)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|9|2712|Eyes Wide Shut (1999)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|
|10|3176|Talented Mr. Ripley, The (1999)|Drama, Mystery, Thriller|1.000000|Matching genres include Drama, Mystery, Thriller.|

## No preferences

Input `{}`. Training history 0. Selected popularity. Insufficient history and no usable preferences. Fallback Insufficient history and no usable preferences.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|318|Shawshank Redemption, The (1994)|Crime, Drama|239.000000|239 training viewers rated this film at least four stars.|
|2|356|Forrest Gump (1994)|Comedy, Drama, Romance, War|227.000000|227 training viewers rated this film at least four stars.|
|3|296|Pulp Fiction (1994)|Comedy, Crime, Drama, Thriller|217.000000|217 training viewers rated this film at least four stars.|
|4|2571|Matrix, The (1999)|Action, Sci-Fi, Thriller|208.000000|208 training viewers rated this film at least four stars.|
|5|593|Silence of the Lambs, The (1991)|Crime, Horror, Thriller|206.000000|206 training viewers rated this film at least four stars.|
|6|260|Star Wars: Episode IV - A New Hope (1977)|Action, Adventure, Sci-Fi|190.000000|190 training viewers rated this film at least four stars.|
|7|2959|Fight Club (1999)|Action, Crime, Drama, Thriller|159.000000|159 training viewers rated this film at least four stars.|
|8|1196|Star Wars: Episode V - The Empire Strikes Back (1980)|Action, Adventure, Sci-Fi|156.000000|156 training viewers rated this film at least four stars.|
|9|110|Braveheart (1995)|Action, Drama, War|154.000000|154 training viewers rated this film at least four stars.|
|10|527|Schindler's List (1993)|Drama, War|148.000000|148 training viewers rated this film at least four stars.|

## Unknown ID

Input `{'user_id': 999999}`. Training history 0. Selected popularity. Insufficient history and no usable preferences. Fallback Insufficient history and no usable preferences.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|318|Shawshank Redemption, The (1994)|Crime, Drama|239.000000|239 training viewers rated this film at least four stars.|
|2|356|Forrest Gump (1994)|Comedy, Drama, Romance, War|227.000000|227 training viewers rated this film at least four stars.|
|3|296|Pulp Fiction (1994)|Comedy, Crime, Drama, Thriller|217.000000|217 training viewers rated this film at least four stars.|
|4|2571|Matrix, The (1999)|Action, Sci-Fi, Thriller|208.000000|208 training viewers rated this film at least four stars.|
|5|593|Silence of the Lambs, The (1991)|Crime, Horror, Thriller|206.000000|206 training viewers rated this film at least four stars.|
|6|260|Star Wars: Episode IV - A New Hope (1977)|Action, Adventure, Sci-Fi|190.000000|190 training viewers rated this film at least four stars.|
|7|2959|Fight Club (1999)|Action, Crime, Drama, Thriller|159.000000|159 training viewers rated this film at least four stars.|
|8|1196|Star Wars: Episode V - The Empire Strikes Back (1980)|Action, Adventure, Sci-Fi|156.000000|156 training viewers rated this film at least four stars.|
|9|110|Braveheart (1995)|Action, Drama, War|154.000000|154 training viewers rated this film at least four stars.|
|10|527|Schindler's List (1993)|Drama, War|148.000000|148 training viewers rated this film at least four stars.|

## Explicit exclusions

Input `{'user_id': 414, 'exclude_ids': [58559, 79132, 1258]}`. Training history 2300. Selected popularity. Highest validation NDCG@10 for returning users. Fallback none.

|rank|movieId|title|genres|score|explanation|
|---|---|---|---|---|---|
|1|60069|WALL·E (2008)|Adventure, Animation, Children, Romance, Sci-Fi|59.000000|59 training viewers rated this film at least four stars.|
|2|2324|Life Is Beautiful (La Vita è bella) (1997)|Comedy, Drama, Romance, War|58.000000|58 training viewers rated this film at least four stars.|
|3|68157|Inglourious Basterds (2009)|Action, Drama, War|57.000000|57 training viewers rated this film at least four stars.|
|4|68954|Up (2009)|Adventure, Animation, Children, Drama|56.000000|56 training viewers rated this film at least four stars.|
|5|1219|Psycho (1960)|Crime, Horror|55.000000|55 training viewers rated this film at least four stars.|
|6|8368|Harry Potter and the Prisoner of Azkaban (2004)|Adventure, Fantasy, IMAX|54.000000|54 training viewers rated this film at least four stars.|
|7|1203|12 Angry Men (1957)|Drama|43.000000|43 training viewers rated this film at least four stars.|
|8|91529|Dark Knight Rises, The (2012)|Action, Adventure, Crime, IMAX|41.000000|41 training viewers rated this film at least four stars.|
|9|2628|Star Wars: Episode I - The Phantom Menace (1999)|Action, Adventure, Sci-Fi|40.000000|40 training viewers rated this film at least four stars.|
|10|72998|Avatar (2009)|Action, Adventure, IMAX, Sci-Fi|39.000000|39 training viewers rated this film at least four stars.|