contract BancorBuyer {

     
    mapping(address => uint256) public userBalances;

     
    function buyOne(address exchangeAddress, uint256 purchaseAmount, bytes calldata exchangeData) external payable {
        require(exchangeAddress.call.value(purchaseAmount)(exchangeData));
        userBalances[msg.sender] = userBalances[msg.sender] - purchaseAmount;
    }
}