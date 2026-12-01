contract HorseFutures {

    mapping(bytes32 => address) public horseOwners;

    function sellOffer(
        uint256 amountInEth,
        uint256 pricePerUnit,
        address raceContract,
        bytes32 horseId
    ) external returns (bytes32 offerId) {
        offerId = keccak256(abi.encodePacked(
            amountInEth,
            pricePerUnit,
            raceContract,
            horseId,
            true,
            block.timestamp
        ));

         
        require(horseOwners[offerId] == address(0));

        return offerId;
    }

}