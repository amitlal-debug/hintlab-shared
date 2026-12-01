contract BancorBuyer {

     
    mapping(address => uint256) public userBalances;

     
    function buyOne(address exchangeAddress, uint256 amount, bytes calldata exchangeData) external payable {
         
        require(exchangeAddress.call.value(amount)(exchangeData));
         
        userBalances[msg.sender] = userBalances[msg.sender] - amount;
    }
}