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

"""ORM mappings for the pre-created elastic dashboard MySQL tables."""

import time

from sqlalchemy import BigInteger, Column
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import declarative_base

Base = declarative_base()


def unix_seconds():
    return int(time.time())


class AuditTimestamps:
    created_at = Column(BigInteger, nullable=False, default=unix_seconds)
    updated_at = Column(BigInteger, nullable=False, default=unix_seconds, onupdate=unix_seconds)


def identifier():
    return mysql.VARCHAR(512, collation="utf8mb4_bin")
