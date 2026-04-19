from __future__ import annotations

from pydantic import BaseModel, Field


class PublishedDate(BaseModel):
    machine: str | None = None  # YYYY or YYYY-MM-DD
    printable: str | None = None  # human-readable English


class SearchGame(BaseModel):
    tuid: str
    title: str
    link: str
    author: str
    devsys: str | None = None
    published: PublishedDate | None = None
    average_rating: float | None = Field(None, alias="averageRating")
    num_ratings: int | None = Field(None, alias="numRatings")
    star_rating: float | None = Field(None, alias="starRating")
    star_sort: float | None = Field(None, alias="starSort")
    cover_art_link: str | None = Field(None, alias="coverArtLink")
    play_time_in_minutes: int | None = Field(None, alias="playTimeInMinutes")

    model_config = {"populate_by_name": True}


class SearchList(BaseModel):
    tuid: str
    title: str
    link: str
    desc: str | None = None
    creator_id: str | None = Field(None, alias="creatorID")
    creator_name: str | None = Field(None, alias="creatorName")
    num_items: int | None = Field(None, alias="numItems")

    model_config = {"populate_by_name": True}


class SearchPoll(BaseModel):
    tuid: str
    title: str
    link: str
    desc: str | None = None
    creator_id: str | None = Field(None, alias="creatorID")
    creator_name: str | None = Field(None, alias="creatorName")
    num_games: int | None = Field(None, alias="numGames")
    num_votes: int | None = Field(None, alias="numVotes")

    model_config = {"populate_by_name": True}


class SearchCompetition(BaseModel):
    tuid: str
    title: str
    link: str
    desc: str | None = None
    num_games: int | None = Field(None, alias="numGames")
    num_divisions: int | None = Field(None, alias="numDivisions")

    model_config = {"populate_by_name": True}


class SearchMember(BaseModel):
    tuid: str
    name: str
    link: str
    location: str | None = None
    badge: str | None = None
    picture_link: str | None = Field(None, alias="pictureLink")

    model_config = {"populate_by_name": True}


class SearchTag(BaseModel):
    id: str
    num_games: int | None = Field(None, alias="numGames")
    link: str

    model_config = {"populate_by_name": True}


class Download(BaseModel):
    url: str
    play_online_url: str | None = Field(None, alias="playOnlineUrl")
    title: str
    desc: str | None = None
    is_game: bool | None = Field(None, alias="isGame")
    format: str | None = None

    model_config = {"populate_by_name": True}


class GameTag(BaseModel):
    name: str
    tagcnt: int  # users who applied this tag to this game
    gamecnt: int  # games that have this tag


class Game(BaseModel):
    # identification
    tuid: str
    ifids: list[str] = Field(default_factory=list)
    format: str | None = None

    # bibliographic
    title: str
    author: str
    language: str | None = None
    first_published: str | None = Field(None, alias="firstpublished")
    genre: str | None = None
    description: str | None = None  # may contain HTML

    # links
    link: str
    url: str | None = None  # author's external URL
    primary_play_online_url: str | None = Field(None, alias="primaryPlayOnlineUrl")
    cover_art_url: str | None = None

    # ratings
    average_rating: float | None = Field(None, alias="averageRating")
    star_rating: float | None = Field(None, alias="starRating")
    rating_count_avg: int | None = Field(None, alias="ratingCountAvg")
    rating_count_tot: int | None = Field(None, alias="ratingCountTot")

    play_time_in_minutes: int | None = Field(None, alias="playTimeInMinutes")
    downloads: list[Download] = Field(default_factory=list)
    tags: list[GameTag] = Field(default_factory=list)

    model_config = {"populate_by_name": True}
