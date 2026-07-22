import re

from app.haystack_framework.haystack_interface import HaystackInterface


def main():
    system = HaystackInterface()

    running = True
    while running:
        user_input = input("> ")
        if user_input == "exit":
            running = False
            continue
        if user_input == "list":
            print(system.list_documents())
            continue
        # add <name> <path>, <name2> <path2>, ...
        if re.match(r"^add\s(.*?)$", user_input):
            print(modify(system, add_content=re.match(r"^add\s(.*?)$", user_input).group(1)))
            continue
        # remove <name> <name2> ...
        if re.match(r"^remove\s(.*?)$", user_input):
            print(modify(system, remove_content=re.match(r"^remove\s(.*?)$", user_input).group(1)))
            continue
        # modify <add_name> <add_path>, ...; <remove_name> ...
        if re.match(r"^modify\s(.*?)$", user_input):
            add, remove = re.match(r"^modify\s(.*?)$", user_input).group(1).split(";")
            print(modify(system, add_content=add, remove_content=remove))
            continue
        # query <content>
        if re.match(r"^query\s(.*?)$", user_input):
            print(system.query(query=re.match(r"^query\s(.*?)$", user_input).group(1), complex_query=False))
            continue
        # queryc <content>
        if re.match(r"^queryc\s(.*?)$", user_input):
            print(system.query(query=re.match(r"^queryc\s(.*?)$", user_input).group(1), complex_query=True))
            continue
        print("Command not found!")


def modify(system: HaystackInterface, add_content: str = None, remove_content: str = None) -> str:
    if add_content is not None and remove_content is not None:
        return system.modify_document_store(add_documents=_process_add_files(add_content),
                                            delete_documents=_process_remove_files(remove_content))
    elif add_content is not None:
        return system.modify_document_store(add_documents=_process_add_files(add_content))
    elif remove_content is not None:
        return system.modify_document_store(delete_documents=_process_remove_files(remove_content))


def _process_add_files(content: str) -> [(str, str)]:
    split_content = content.split(",")
    document_tuples = []
    for string in split_content:
        values = string.strip().split(" ")
        name_path_tuple: (str, str) = (values[0], values[1])
        document_tuples.append(name_path_tuple)
    return document_tuples


def _process_remove_files(content: str) -> [str]:
    return content.split(" ")


# Dokumente
# modulhandbuch ./data/pdf/informationsystems-module-handbook.pdf
# programming ./data/pdf/programming-module.pdf
# modelling ./data/pdf/modelling-module.pdf
# software-engineering ./data/pdf/software-engineering-module.pdf
# modellingpart ./data/pdf/modelling-module-part.pdf
# add programming ./data/pdf/programming-module.pdf, modelling ./data/pdf/modelling-module.pdf

if __name__ == "__main__":
    main()

#  > when can you write your bachelor thesis?
#  The 6th semester is the most important semester for writing your bachelor thesis.

#  > who is the professor of applied informatics modelling?
#  Andreas Oberweis is the professor of applied informatics modelling.
