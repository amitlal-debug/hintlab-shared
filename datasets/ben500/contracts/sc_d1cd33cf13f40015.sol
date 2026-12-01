contract EllipseMarket {
    address public marketMakerLibrary;

    modifier onlyOwner {
        require(marketMakerLibrary == msg.sender);
        _;
    }

    function EllipseMarketMaker(address _marketMakerLibrary, bytes32 marketData) public onlyOwner {
        require(_marketMakerLibrary.delegatecall(marketData));
    }
}