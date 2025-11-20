from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any
import asyncio

import graphrag.api as api
from graphrag.config.load_config import load_config
from graphrag.config.models.graph_rag_config import GraphRagConfig
from graphrag.utils.api import create_storage_from_config
from graphrag.utils.storage import load_table_from_storage, storage_has_table


async def _resolve_output_files(
    config: GraphRagConfig,
    output_list: list[str],
    optional_list: list[str] | None = None,
) -> dict[str, Any]:
    dataframe_dict: dict[str, Any] = {}
    if config.outputs:
        dataframe_dict["multi-index"] = True
        dataframe_dict["num_indexes"] = len(config.outputs)
        dataframe_dict["index_names"] = list(config.outputs.keys())
        for output in config.outputs.values():
            storage_obj = create_storage_from_config(output)
            for name in output_list:
                if name not in dataframe_dict:
                    dataframe_dict[name] = []
                df_value = await load_table_from_storage(name=name, storage=storage_obj)
                dataframe_dict[name].append(df_value)
            if optional_list:
                for optional_file in optional_list:
                    if optional_file not in dataframe_dict:
                        dataframe_dict[optional_file] = []
                    file_exists = await storage_has_table(optional_file, storage_obj)
                    if file_exists:
                        df_value = await load_table_from_storage(
                            name=optional_file, storage=storage_obj
                        )
                        dataframe_dict[optional_file].append(df_value)
        return dataframe_dict
    dataframe_dict["multi-index"] = False
    storage_obj = create_storage_from_config(config.output)
    for name in output_list:
        df_value = await load_table_from_storage(name=name, storage=storage_obj)
        dataframe_dict[name] = df_value
    if optional_list:
        for optional_file in optional_list:
            file_exists = await storage_has_table(optional_file, storage_obj)
            if file_exists:
                df_value = await load_table_from_storage(
                    name=optional_file, storage=storage_obj
                )
                dataframe_dict[optional_file] = df_value
            else:
                dataframe_dict[optional_file] = None
    return dataframe_dict


async def _run_once(
    method: str,
    query: str,
    config: GraphRagConfig,
    dataframe_dict: dict[str, Any],
    community_level: int,
    dynamic_community_selection: bool,
    response_type: str,
    streaming: bool,
    verbose: bool,
) -> str:
    if method == "global":
        if dataframe_dict["multi-index"]:
            response, _ = await api.multi_index_global_search(
                config=config,
                entities_list=dataframe_dict["entities"],
                communities_list=dataframe_dict["communities"],
                community_reports_list=dataframe_dict["community_reports"],
                index_names=dataframe_dict["index_names"],
                community_level=community_level,
                dynamic_community_selection=dynamic_community_selection,
                response_type=response_type,
                streaming=streaming,
                query=query,
                verbose=verbose,
            )
            return response
        entities = dataframe_dict["entities"]
        communities = dataframe_dict["communities"]
        community_reports = dataframe_dict["community_reports"]
        if streaming:
            full = ""
            async for chunk in api.global_search_streaming(
                config=config,
                entities=entities,
                communities=communities,
                community_reports=community_reports,
                community_level=community_level,
                dynamic_community_selection=dynamic_community_selection,
                response_type=response_type,
                query=query,
                verbose=verbose,
            ):
                full += chunk
                print(chunk, end="", flush=True)
            print()
            return full
        response, _ = await api.global_search(
            config=config,
            entities=entities,
            communities=communities,
            community_reports=community_reports,
            community_level=community_level,
            dynamic_community_selection=dynamic_community_selection,
            response_type=response_type,
            query=query,
            verbose=verbose,
        )
        return response
    if method == "local":
        names = ["entities", "communities", "community_reports", "text_units", "relationships"]
        if dataframe_dict["multi-index"]:
            response, _ = await api.multi_index_local_search(
                config=config,
                entities_list=dataframe_dict["entities"],
                communities_list=dataframe_dict["communities"],
                community_reports_list=dataframe_dict["community_reports"],
                text_units_list=dataframe_dict["text_units"],
                relationships_list=dataframe_dict["relationships"],
                covariates_list=dataframe_dict.get("covariates"),
                index_names=dataframe_dict["index_names"],
                community_level=community_level,
                response_type=response_type,
                streaming=streaming,
                query=query,
                verbose=verbose,
            )
            return response
        entities = dataframe_dict["entities"]
        communities = dataframe_dict["communities"]
        community_reports = dataframe_dict["community_reports"]
        text_units = dataframe_dict["text_units"]
        relationships = dataframe_dict["relationships"]
        covariates = dataframe_dict.get("covariates")
        if streaming:
            full = ""
            async for chunk in api.local_search_streaming(
                config=config,
                entities=entities,
                communities=communities,
                community_reports=community_reports,
                text_units=text_units,
                relationships=relationships,
                covariates=covariates,
                community_level=community_level,
                response_type=response_type,
                query=query,
                verbose=verbose,
            ):
                full += chunk
                print(chunk, end="", flush=True)
            print()
            return full
        response, _ = await api.local_search(
            config=config,
            entities=entities,
            communities=communities,
            community_reports=community_reports,
            text_units=text_units,
            relationships=relationships,
            covariates=covariates,
            community_level=community_level,
            response_type=response_type,
            query=query,
            verbose=verbose,
        )
        return response
    if method == "drift":
        if dataframe_dict["multi-index"]:
            response, _ = await api.multi_index_drift_search(
                config=config,
                entities_list=dataframe_dict["entities"],
                communities_list=dataframe_dict["communities"],
                community_reports_list=dataframe_dict["community_reports"],
                text_units_list=dataframe_dict["text_units"],
                relationships_list=dataframe_dict["relationships"],
                index_names=dataframe_dict["index_names"],
                community_level=community_level,
                response_type=response_type,
                streaming=streaming,
                query=query,
                verbose=verbose,
            )
            return response
        entities = dataframe_dict["entities"]
        communities = dataframe_dict["communities"]
        community_reports = dataframe_dict["community_reports"]
        text_units = dataframe_dict["text_units"]
        relationships = dataframe_dict["relationships"]
        if streaming:
            full = ""
            async for chunk in api.drift_search_streaming(
                config=config,
                entities=entities,
                communities=communities,
                community_reports=community_reports,
                text_units=text_units,
                relationships=relationships,
                community_level=community_level,
                response_type=response_type,
                query=query,
                verbose=verbose,
            ):
                full += chunk
                print(chunk, end="", flush=True)
            print()
            return full
        response, _ = await api.drift_search(
            config=config,
            entities=entities,
            communities=communities,
            community_reports=community_reports,
            text_units=text_units,
            relationships=relationships,
            community_level=community_level,
            response_type=response_type,
            query=query,
            verbose=verbose,
        )
        return response
    if method == "basic":
        if dataframe_dict["multi-index"]:
            response, _ = await api.multi_index_basic_search(
                config=config,
                text_units_list=dataframe_dict["text_units"],
                index_names=dataframe_dict["index_names"],
                streaming=streaming,
                query=query,
                verbose=verbose,
            )
            return response
        text_units = dataframe_dict["text_units"]
        if streaming:
            full = ""
            async for chunk in api.basic_search_streaming(
                config=config,
                text_units=text_units,
                query=query,
                verbose=verbose,
            ):
                full += chunk
                print(chunk, end="", flush=True)
            print()
            return full
        response, _ = await api.basic_search(
            config=config,
            text_units=text_units,
            query=query,
            verbose=verbose,
        )
        return response
    raise ValueError("Invalid method")


async def main() -> None:
    parser = argparse.ArgumentParser(description="GraphRAG interactive/batch query")
    parser.add_argument("--root", "-r", type=Path, default=Path("."))
    parser.add_argument("--method", "-m", type=str, default="global")
    parser.add_argument("--response-type", type=str, default="Multiple Paragraphs")
    parser.add_argument("--streaming", action="store_true")
    parser.add_argument("--file", type=Path)
    parser.add_argument("--community-level", type=int, default=2)
    parser.add_argument("--dynamic-community-selection", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    cli_overrides: dict[str, Any] = {}
    config = load_config(root, None, cli_overrides)

    if args.method in ("global", "drift"):
        outputs = ["entities", "communities", "community_reports"]
        optional = []
    elif args.method == "local":
        outputs = [
            "entities",
            "communities",
            "community_reports",
            "text_units",
            "relationships",
        ]
        optional = ["covariates"]
    elif args.method == "basic":
        outputs = ["text_units"]
        optional = []
    else:
        print("Invalid method", file=sys.stderr)
        sys.exit(2)

    dataframe_dict = await _resolve_output_files(config, outputs, optional)

    async def handle_query(q: str) -> None:
        q = q.strip()
        if not q:
            return
        print(f"Q: {q}")
        resp = await _run_once(
            method=args.method,
            query=q,
            config=config,
            dataframe_dict=dataframe_dict,
            community_level=args.community_level,
            dynamic_community_selection=args.dynamic_community_selection,
            response_type=args.response_type,
            streaming=args.streaming,
            verbose=args.verbose,
        )
        if not args.streaming:
            print(resp)

    if args.file:
        for line in args.file.read_text(encoding="utf-8").splitlines():
            await handle_query(line)
        return

    print("Enter queries. Type /exit to quit.")
    while True:
        try:
            line = input("Q> ")
        except EOFError:
            break
        if line.strip() in {"/exit", ":q", "exit"}:
            break
        await handle_query(line)


if __name__ == "__main__":
    asyncio.run(main())