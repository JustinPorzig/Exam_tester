# Makefile für die Exam-Controller-Binary (wird auch von start_exam.sh genutzt)
CC      ?= gcc
CFLAGS  ?= -Wall -Wextra -Werror -O2

all: exam

exam: exam.c
	$(CC) $(CFLAGS) -o exam exam.c

clean:
	rm -f exam

.PHONY: all clean