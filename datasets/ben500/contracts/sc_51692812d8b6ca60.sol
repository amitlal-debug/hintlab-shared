contract HorseFutures {

     
    mapping(bytes32 => address) public offerOwner;

     
    function sellOffer(
        uint256 amount,
        uint256 price,
        address race,
        bytes32 horse
    ) external returns (bytes32) {
         
        bytes32 offerId = keccak256(abi.encodePacked(
            amount,
            price,
            race,
            horse,
            true,
            block.timestamp
        ));

         
        require(offerOwner[offerId] == address(0), "Offer ID already exists");

        return offerId;
    }

}