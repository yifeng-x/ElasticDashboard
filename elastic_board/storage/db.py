# Copyright 2026 The DLRover Authors. All rights reserved.
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Adapt ZA38's synchronous generator to a per-operation session scope."""

from collections.abc import Callable
from contextlib import AbstractContextManager, contextmanager

from sqlalchemy.orm import Session

SessionFactory = Callable[[], AbstractContextManager[Session]]


def get_session_factory() -> SessionFactory:
    # Import at startup so injected services and isolated tests do not load ZA38.
    from za38 import get_db_session as za38_get_db_session

    # Each call creates a fresh generator. ZA38 owns cleanup, the store owns commit.
    return contextmanager(za38_get_db_session)
