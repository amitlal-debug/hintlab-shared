contract IcoRocketFuel {
     
    enum SaleState {Closed}

     
    struct CrowdsaleDetails {
        uint256 endTime;         
        bool wasClosedEarly;    
        SaleState currentState;  
    }

     
    mapping(address => CrowdsaleDetails) public activeCrowdsales;

     
    function finalize(address tokenAddress) external {
        require(block.timestamp >= activeCrowdsales[tokenAddress].endTime, "Crowdsale not yet ended");
        activeCrowdsales[tokenAddress].currentState = SaleState.Closed;
    }
}